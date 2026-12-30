import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location("preflight", Path(__file__).resolve().parents[1] / "installer/xlxd-preflight.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class ValidationTests(unittest.TestCase):
    def test_callsign(self):
        for value in ("XLX153", "XLX0AB"):
            self.assertTrue(p.valid_callsign(value))
        for value in ("XLX15", "XLX1534", "xlx153", "XLX;53"):
            self.assertFalse(p.valid_callsign(value))

    def test_hostname(self):
        self.assertTrue(p.valid_hostname("xlx153.example.org"))
        for value in ("https://example.org", "bad-.example.org", "127.0.0.1", "a..org", "example.org/"):
            self.assertFalse(p.valid_hostname(value))

    def test_email_and_text(self):
        self.assertTrue(p.valid_email("radio+support@example.org"))
        for value in ("a@@example.org", "x\n@example.org", "a..b@example.org", "your_email"):
            self.assertFalse(p.valid_email(value))
        self.assertTrue(p.valid_text("a"*100, 100))
        self.assertFalse(p.valid_text("a"*101, 100))
        self.assertFalse(p.valid_text("newline\n", 100))

    def test_echo_defaults(self):
        self.assertEqual(p.parse_peers("", "XLX153", "E"), [("ECHO", "127.0.0.1", "E")])
        self.assertEqual(p.parse_peers("", "XLX153", None), [])
        self.assertEqual(len(p.parse_peers("ECHO 127.0.0.1 G", "XLX153", "G")), 1)

    def test_valid_import(self):
        self.assertEqual(p.parse_peers("# comment\nXLX839 peer.example.org F # approved", "XLX153", "E"),
                         [("ECHO", "127.0.0.1", "E"), ("XLX839", "peer.example.org", "F")])

    def test_reject_import(self):
        for data in ("XLX839 peer.example.org E", "XLX153 peer.example.org F",
                     "ECHO 127.0.0.1 F", "XLX839 invalid F", "XLX839 peer.example.org FF",
                     "XLX839 peer.example.org F\nXLX839 peer.example.org C",
                     "XLX839 peer.example.org F extra", "XLX839 127.0.0.1 F"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                p.parse_peers(data, "XLX153", "E")


class HostSafetyTests(unittest.TestCase):
    def test_wrong_os(self):
        with patch.object(p.platform, "freedesktop_os_release", return_value={"ID":"debian", "VERSION_ID":"12"}):
            with self.assertRaisesRegex(RuntimeError, "Debian 13"):
                p.preflight()

    def test_occupied_installation(self):
        def fake_run(*args):
            if args[0] == "systemctl":
                return SimpleNamespace(returncode=0, stdout="not-found\n")
            return SimpleNamespace(returncode=1, stdout="")
        with patch.object(p.platform, "freedesktop_os_release", return_value={"ID":"debian", "VERSION_ID":"13"}), \
             patch.object(p.platform, "machine", return_value="x86_64"), \
             patch.object(p.os, "geteuid", return_value=0), \
             patch.object(p.shutil, "which", return_value="/mock/tool"), \
             patch.object(p.os.path, "lexists", side_effect=lambda path: path == "/xlxd"), \
             patch.object(p, "run", side_effect=fake_run):
            with self.assertRaisesRegex(RuntimeError, "clean install blocked"):
                p.preflight()


if __name__ == "__main__":
    unittest.main()
