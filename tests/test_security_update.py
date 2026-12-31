"""Static checks for the ZeroNAS-only update; not BitBake execution."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAYER = ROOT / "meta-zeronas"
SAMBA = LAYER / "recipes-connectivity/samba/samba_4.23.11.bbappend"
TALLOC = LAYER / "recipes-support/libtalloc/libtalloc_2.4.4.bbappend"


class SecurityUpdateTests(unittest.TestCase):
    def test_scoped_version_source_and_checksum(self):
        for path, version, name in (
            (SAMBA, "4.23.15", "zeronas_samba"),
            (TALLOC, "2.6.0", "zeronas_talloc"),
        ):
            with self.subTest(path=path):
                data = path.read_text()
                self.assertIn(f'PV:zeronas = "{version}"', data)
                self.assertIn('S:zeronas = ', data)
                self.assertIn('SRC_URI:remove:zeronas = ', data)
                self.assertIn('SRC_URI:append:zeronas = ', data)
                self.assertIn(f';name={name}', data)
                self.assertRegex(data, rf'SRC_URI\[{name}\.sha256sum\] = "[a-f0-9]{{64}}"')
                self.assertNotIn('SRC_URI[sha256sum]', data)
                self.assertIsNone(re.search(r'^PV\s*=', data, re.M))

    def test_samba_patch_removals(self):
        data = SAMBA.read_text()
        self.assertIn('0001-lib-replace-Implement-memset_explicit.patch', data)
        self.assertIn('0002-lib-replace-Add-test-for-memset_explicit.patch', data)
        self.assertEqual(len(re.findall(r'file://[^\s]+\.patch', data)), 2)

    def test_talloc_rebased_patch(self):
        data = TALLOC.read_text()
        patch = TALLOC.parent / "files/0001-talloc-2.6.0-rebase-configure-options.patch"
        self.assertIn('FILESEXTRAPATHS:prepend:zeronas', data)
        self.assertIn('file://' + patch.name, data)
        self.assertIn('Upstream-Status: Inappropriate', patch.read_text())
        self.assertIn("Checking for _Static_assert", patch.read_text())

    def test_candidate_version_and_documentation(self):
        self.assertIn('DISTRO_VERSION = "0.3.0-dev"',
                      (LAYER / "conf/distro/zeronas.conf").read_text())
        doc = (ROOT / "docs/security-update.md").read_text()
        for path in (SAMBA, TALLOC):
            digest = re.search(r'"([a-f0-9]{64})"', path.read_text()).group(1)
            self.assertIn(digest, doc)
        self.assertIn("not a BitBake do_patch", doc)
