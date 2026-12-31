"""Host tests for private configuration; never execute real target operations."""
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ADMIN = ROOT / "meta-zeronas/recipes-zeronas/zeronas-admin/files/zeronas-admin"
GEN = ROOT / "scripts/make-private-config.py"
spec = importlib.util.spec_from_file_location("private_config", GEN)
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)
FIELDS = {
    "WIFI_COUNTRY": "ES",
    "WIFI_SSID": "Test Network",
    "WIFI_PSK": "a" * 64,
    "STORAGE_UUID": "12345678-1234-1234-1234-123456789abc",
    "SMB_PASSWORD": "fake-secret=for-tests",
    "SSH_PUBLIC_KEY": "",
}


class AdminTests(unittest.TestCase):
    def validate(self, path):
        return subprocess.run(["sh", str(ADMIN), "validate-config", str(path)],
                              capture_output=True, text=True)

    def test_known_wpa_psk(self):
        self.assertEqual(generator.derive_psk("IEEE", "password"),
                         "f42c6fc52df0ebef9ebb4b90b38a5f902e83fe1b135a70e23aed762e9710a12e")

    def test_private_generator_and_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private.conf"
            generator.create_private(path, FIELDS)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            result = self.validate(path)
            self.assertEqual(result.returncode, 0, result.stderr)
            for field in ("WIFI_PSK", "SMB_PASSWORD"):
                self.assertNotIn(FIELDS[field], result.stdout + result.stderr)
            with self.assertRaises(FileExistsError):
                generator.create_private(path, FIELDS)

    def test_literal_no_shell_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            path, marker = Path(directory) / "private.conf", Path(directory) / "executed"
            fields = dict(FIELDS, SMB_PASSWORD=f'$(touch {marker})=literal')
            generator.create_private(path, fields)
            result = self.validate(path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(marker.exists())
            self.assertNotIn(fields["SMB_PASSWORD"], result.stdout + result.stderr)

    def test_rejects_bad_keys_values_and_permissions(self):
        cases = [
            {"WIFI_PSK": "no"},
            {"STORAGE_UUID": "bad"},
            {"WIFI_SSID": 'a"b'},
            {"SMB_PASSWORD": "too-short"},
            {"SSH_PUBLIC_KEY": "ssh-ed25519 invalid"},
            {"UNKNOWN": "not-approved"},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private.conf"
            for change in cases:
                with self.subTest(change=change):
                    generator.create_private(path, dict(FIELDS, **change))
                    self.assertNotEqual(self.validate(path).returncode, 0)
                    path.unlink()
            generator.create_private(path, FIELDS)
            path.chmod(0o644)
            self.assertNotEqual(self.validate(path).returncode, 0)
            path.chmod(0o600)
            link = path.with_suffix(".link")
            link.symlink_to(path)
            self.assertNotEqual(self.validate(link).returncode, 0)
            with path.open("a") as f:
                f.write("WIFI_COUNTRY=ES\n")
            self.assertNotEqual(self.validate(path).returncode, 0)

    def test_syntax_and_package(self):
        subprocess.run(["sh", "-n", str(ADMIN)], check=True)
        self.assertIn("zeronas-admin", (ROOT / "meta-zeronas/recipes-core/images/zeronas-image.bb").read_text())
        self.assertIn("setup-stdin", ADMIN.read_text())
        self.assertIn("zeronas-storage configure", ADMIN.read_text())
        self.assertNotIn("eval ", "\n".join(line for line in ADMIN.read_text().splitlines() if not line.startswith("#")))
