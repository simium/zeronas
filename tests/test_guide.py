"""Static checks for the packaged offline runbook; never execute its examples."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "meta-zeronas/recipes-zeronas/zeronas-guide"
IMAGE = ROOT / "meta-zeronas/recipes-core/images/zeronas-image.bb"


class OperatorGuideTests(unittest.TestCase):
    def test_guide_packaging(self):
        recipe = (GUIDE / "zeronas-guide_0.1.bb").read_text()
        self.assertIn('file://README', recipe)
        self.assertIn('inherit allarch', recipe)
        self.assertIn('install -m 0644 ${UNPACKDIR}/README ${D}${datadir}/zeronas/README', recipe)
        self.assertIn('FILES:${PN} += "${datadir}/zeronas/README"', recipe)
        self.assertIn('    zeronas-guide ', IMAGE.read_text())
        self.assertIn('cat /usr/share/zeronas/README', (ROOT / 'README.md').read_text())

    def test_manual_provisioning_and_lifecycle_commands(self):
        guide = (GUIDE / 'files/README').read_text()
        for command in ('zeronas-wifi-setup ES', 'networkctl reconfigure wlan0',
                        'ssh-keygen -lf', 'BatchMode=yes', 'lsblk -f',
                        'zeronas-storage configure "$UUID"', 'systemctl start srv-nas.mount',
                        'zeronas-samba setup', 'systemctl enable --now zeronas-smb.service',
                        'systemctl stop srv-nas.mount', 'systemctl --failed',
                        "journalctl -b -u 'zeronas-hotplug@*.service'", 'ss -lntp',
                        'smbclient', 'cmp upload.bin download.bin', 'iperf3',
                        'smartctl -a "$DISK"', 'e2fsck -fn "$DEV"'):
            with self.subTest(command=command):
                self.assertIn(command, guide)

    def test_guide_no_baked_identifiers_or_destructive_disk_commands(self):
        guide = (GUIDE / 'files/README').read_text()
        self.assertIsNone(re.search(r'\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b', guide, re.I))
        self.assertIsNone(re.search(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', guide))
        self.assertIsNone(re.search(r'^\s*(?:sudo\s+)?(?:mkfs(?:\.\w+)?|wipefs|parted|fdisk)\s', guide, re.M))
        self.assertNotIn('StrictHostKeyChecking=no', guide)
        self.assertNotIn('pdbedit -L -w', guide)
        self.assertIn('DO NOT unplug', guide)
        self.assertIn('Never', guide)


if __name__ == '__main__':
    unittest.main()
