"""Host tests for the pure fstab renderer and fail-fast CLI validation."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
STORAGE = ROOT / "meta-zeronas/recipes-zeronas/zeronas-storage/files/zeronas-storage"
WIFI = ROOT / "meta-zeronas/recipes-zeronas/zeronas-network/files/zeronas-wifi-setup"
UUID = "12345678-1234-1234-1234-123456789abc"
OTHER = "abcdef01-2345-6789-abcd-ef0123456789"
BASE = "# test\n/dev/root / ext4 defaults 1 1\n"
ENTRY = f"UUID={UUID} /srv/nas ext4 defaults,noatime,nofail,x-systemd.device-timeout=60s,x-systemd.device-bound 0 2 # zeronas-managed\n"


def invoke(script, args, data=""):
    return subprocess.run(["sh", str(script), *args], input=data, text=True,
                          capture_output=True)


class ProvisioningTests(unittest.TestCase):
    def test_shell_syntax(self):
        for script in (STORAGE, WIFI):
            subprocess.run(["sh", "-n", str(script)], check=True)

    def test_render_preserves_existing_entries(self):
        result = invoke(STORAGE, ["render", UUID], BASE)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, BASE + ENTRY)

    def test_render_is_idempotent(self):
        result = invoke(STORAGE, ["render", UUID], BASE + ENTRY)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, BASE + ENTRY)

    def test_render_replaces_managed_entry(self):
        result = invoke(STORAGE, ["render", OTHER], BASE + ENTRY)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, BASE + ENTRY.replace(UUID, OTHER))

    def test_render_preserves_comment(self):
        base = BASE + "# /srv/nas ext4 disabled\n"
        result = invoke(STORAGE, ["render", UUID], base)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, base + ENTRY)

    def test_rejects_unmanaged_entry_even_if_same_uuid(self):
        result = invoke(STORAGE, ["render", UUID], BASE + ENTRY.split(" #")[0] + "\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Conflicting", result.stderr)

    def test_rejects_duplicate_managed_entries(self):
        result = invoke(STORAGE, ["render", UUID], BASE + ENTRY * 2)
        self.assertNotEqual(result.returncode, 0)

    def test_rejects_invalid_uuid_before_access(self):
        for value in ("bad", UUID + "\n", UUID + " /"):
            for action in ("render", "configure"):
                with self.subTest(value=value, action=action):
                    result = invoke(STORAGE, [action, value], BASE)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")

    def test_uppercase_uuid_normalization(self):
        result = invoke(STORAGE, ["render", UUID.upper()], BASE)
        self.assertEqual(result.stdout, BASE + ENTRY)

    def test_wifi_invalid_country_and_missing_arg(self):
        for args in ([], ["es"], ["ES\n"], ["ESP"]):
            self.assertEqual(invoke(WIFI, args).returncode, 2)

    def test_network_file_is_generic(self):
        conf = WIFI.parent / "25-wlan0.network"
        self.assertIn("Name=wlan0", conf.read_text())
        self.assertIn("DHCP=ipv4", conf.read_text())
        self.assertNotIn("psk", conf.read_text())


if __name__ == "__main__":
    unittest.main()
