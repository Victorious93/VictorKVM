import base64
import unittest
from victorkvm import render, profile


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.files = render("192.168.50.2", "192.168.50.0/24")

    def test_reject_unsafe_inputs(self):
        for host, subnet in [("8.8.8.8", "10.0.0.0/24"), ("10.0.0.2", "0.0.0.0/0"),
                             ("10.0.0.2", "10.0.0.0/8"), ("10.0.0.2", "8.8.8.0/24"),
                             ("10.0.0.2\nX", "10.0.0.0/24"), ("10.0.0.255", "10.0.0.0/24")]:
            with self.subTest(host=host, subnet=subnet), self.assertRaises(ValueError):
                render(host, subnet)

    def test_private_filter(self):
        rules = self.files["victorkvm.nft"]
        self.assertIn("ip daddr 192.168.50.2 ip saddr 192.168.50.0/24", rules)
        self.assertIn("tcp dport 21115-21119 drop", rules)
        self.assertIn("udp dport 21116 drop", rules)
        self.assertNotIn("flush ruleset", rules)

    def test_services(self):
        for role in ("id", "relay"):
            unit = self.files[f"victorkvm-{role}.service"]
            for setting in ("Requires=victorkvm-filter.service", "User=victorkvm",
                            "UMask=0077", " -k _", "StateDirectoryMode=0700"):
                self.assertIn(setting, unit)
        self.assertIn("hbbs -k _ -r 192.168.50.2:21117", self.files["victorkvm-id.service"])
        self.assertIn("ExecStartPre=", self.files["victorkvm-relay.service"])

    def test_overlay(self):
        self.assertIn("100.64.1.9/32", render("100.64.1.2", "100.64.1.9/32")["victorkvm.nft"])

    def test_profile(self):
        key = base64.b64encode(bytes(32)).decode()
        self.assertEqual(profile("10.0.0.2", key + "\n"),
                         f"ID server: 10.0.0.2:21116\nRelay server: 10.0.0.2:21117\nKey: {key}")
        for invalid in ("garbage!", base64.b64encode(bytes(64)).decode()):
            with self.assertRaises(ValueError):
                profile("10.0.0.2", invalid)
