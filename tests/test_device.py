"""Device-number and synthetic sysfs checks; no real disks touched."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "meta-zeronas/recipes-zeronas/zeronas-storage/files/zeronas-device"


def invoke(*args):
    return subprocess.run(["sh", str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class DeviceTests(unittest.TestCase):
    def test_shell_syntax(self):
        subprocess.run(["sh", "-n", str(SCRIPT)], check=True)

    def test_linux_device_encoding(self):
        for major, minor in [(8, 1), (179, 2), (259, 256), (4095, 1048575)]:
            with self.subTest(major=major, minor=minor):
                result = invoke("number", f"{major}:{minor}")
                self.assertEqual(result.returncode, 0)
                self.assertEqual(int(result.stdout), os.makedev(major, minor))

    def test_invalid_device_encoding(self):
        for value in ("r", "8:", "a:1", "8:1\n8:2", "-1:2", "4096:1", "8:1048576"):
            self.assertNotEqual(invoke("number", value).returncode, 0)

    def test_sysfs_usb_partition_ancestry(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            usb = root / "bus/usb"
            usb.mkdir(parents=True)
            block = root / "class/block"
            block.mkdir(parents=True)
            parent = root / "devices/platform/usb1/1-1"
            part = parent / "host0/target0/block/sda/sda1"
            part.mkdir(parents=True)
            (parent / "subsystem").symlink_to(usb)
            (block / "sda1").symlink_to(part)
            # No simulated ID_BUS property: the physical USB ancestor suffices.
            self.assertEqual(invoke("ancestry", root, block / "sda1").returncode, 0)

    def test_non_usb_and_false_usb_name_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "bus/usb").mkdir(parents=True)
            (root / "bus/mmc").mkdir()
            parent = root / "devices/platform/usb-in-name-only"
            part = parent / "block/mmcblk0/mmcblk0p2"
            part.mkdir(parents=True)
            (parent / "subsystem").symlink_to(root / "bus/mmc")
            self.assertNotEqual(invoke("ancestry", root, part).returncode, 0)
            self.assertNotEqual(invoke("ancestry", root, root / "bus/usb").returncode, 0)

    def test_guard_does_not_use_unsupported_stat_format(self):
        for path in [
            ROOT / "meta-zeronas/recipes-zeronas/zeronas-samba/files/zeronas-samba",
            ROOT / "scripts/benchmark-storage.sh",
        ]:
            self.assertNotIn("stat -c '%r'", path.read_text())


if __name__ == "__main__":
    unittest.main()
