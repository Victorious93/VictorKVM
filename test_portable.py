import configparser
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import portable
import server_asset


class PortableTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "server.zip"
        self.dest = self.root / "verified.zip"

    def test_offline_without_network(self):
        self.src.write_bytes(b"test")
        with patch.object(server_asset, "SHA256", hashlib.sha256(b"test").hexdigest()), \
                patch("server_asset.subprocess.run") as curl:
            server_asset.stage(self.dest, self.src)
            self.assertEqual(self.dest.read_bytes(), b"test")
            curl.assert_not_called()

    def test_bad_or_missing_archive_no_fallback(self):
        with patch("server_asset.subprocess.run") as curl:
            with self.assertRaises(FileNotFoundError):
                server_asset.stage(self.dest, self.src)
            self.src.write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                server_asset.stage(self.dest, self.src)
            self.assertFalse(self.dest.exists())
            curl.assert_not_called()

    def test_network_profiles(self):
        for mode, interface in [("usb", "usb0"), ("hotspot", "wlan0")]:
            path, host, clients = portable.generate(mode, self.root)
            cfg = configparser.ConfigParser()
            cfg.read(path)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(cfg["connection"]["interface-name"], interface)
            self.assertFalse(cfg["connection"].getboolean("autoconnect"))
            self.assertEqual(cfg["ipv4"]["address1"], host + "/24")
            self.assertEqual(cfg["ipv4"]["method"], "manual")
            self.assertTrue(cfg["ipv4"].getboolean("never-default"))
            self.assertEqual(clients, host[:-1] + "0/24")
            if mode == "hotspot":
                self.assertRegex(cfg["wifi-security"]["psk"], "^[a-f0-9]{32}$")
            else:
                self.assertNotIn("wifi-security", cfg)
            with self.assertRaises(FileExistsError):
                portable.generate(mode, self.root)
