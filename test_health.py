import base64
import json
from pathlib import Path
import tempfile
import unittest

import health


class Diagnostics(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.host = "192.168.50.2"
        self.clients = "192.168.50.0/24"
        for filename, text in health.render(self.host, self.clients).items():
            base = "etc/systemd/system" if filename.endswith(".service") else "etc"
            path = self.root / base / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.state = self.root / "var/lib/victorkvm"
        self.state.mkdir(mode=0o700, parents=True)
        self.private = self.state / "id_ed25519"
        self.private.write_text("never-export-this")
        self.private.chmod(0o600)
        self.public = self.state / "id_ed25519.pub"
        self.public.write_bytes(base64.b64encode(bytes(32)))
        self.table = "expected"
        self.relay = "hbbr"

    def runner(self, *args, data=None):
        if args[0] == "nft":
            self.assertEqual(args[1:], ("-n", "list", "table", "inet", "victorkvm"))
            return self.table
        if args[0] == "unshare":
            self.assertIn("--net", args)
            self.assertIn(self.clients, data)
            return "expected"
        if args[0] == "systemctl":
            return "active\n"
        if args[0] == "ip":
            return "2: eth0 inet 192.168.50.2/24 scope global"
        self.assertEqual(args[0], "ss")
        return "\n".join(f'LISTEN 0 12 *:{port} *:* users:(("{name}",pid=2,fd=3))'
                         for name, port in [("hbbs", 21115), ("hbbs", 21116), (self.relay, 21117)])

    def report(self):
        return health.inspect(self.host, self.clients, self.runner, self.root)

    def test_redaction_and_reboot_comparison(self):
        first = self.report()
        self.assertTrue(first["ok"])
        self.assertNotIn(self.private.read_text(), json.dumps(first))
        self.assertNotIn(self.public.read_text(), json.dumps(first))
        self.public.write_bytes(base64.b64encode(bytes(range(32))))
        self.assertNotEqual(first["public_key_sha256"], self.report()["public_key_sha256"])

    def test_active_service_does_not_mask_changed_rules(self):
        self.table = "unexpected"
        self.assertEqual(self.report()["checks"]["live_filter"], "fail")

    def test_wrong_process_and_unit_drift(self):
        self.relay = "other"
        (self.root / "etc/systemd/system/victorkvm-relay.service").write_text("changed")
        report = self.report()
        self.assertFalse(report["ok"])
        self.assertEqual(report["checks"]["hbbr_tcp"], "fail")
        self.assertEqual(report["checks"]["victorkvm-relay.service"], "fail")

    def test_inaccessible_tools(self):
        def denied(*args):
            raise PermissionError()
        self.assertFalse(health.inspect(self.host, self.clients, denied, self.root)["ok"])

    def test_unsafe_key_and_missing_file(self):
        self.private.chmod(0o644)
        self.assertFalse(self.report()["ok"])
        self.private.unlink()
        self.assertNotIn("public_key_sha256", self.report())
