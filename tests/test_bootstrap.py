"""Host-side checks only; these do not run BitBake or touch a storage device."""
import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class BootstrapTests(unittest.TestCase):
    def test_revision_lock(self):
        rows = [line.split() for line in (ROOT / "revisions.lock").read_text().splitlines()]
        self.assertEqual(len(rows), 5)
        self.assertEqual(len({row[0] for row in rows}), 5)
        for path, url, branch, revision in rows:
            self.assertTrue(path.startswith("layers/"))
            self.assertTrue(url.startswith("https://"))
            self.assertIn(branch, ("wrynose", "2.18"))
            self.assertRegex(revision, r"^[0-9a-f]{40}$")

    def test_shell_syntax(self):
        for script in (ROOT / "scripts").glob("*.sh"):
            subprocess.run(["sh", "-n", str(script)], check=True)

    def test_missing_revision_checkout_fails_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                ["sh", str(ROOT / "scripts/check-revisions.sh"), directory],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stderr.count("MISSING "), 5)
            self.assertEqual(list(pathlib.Path(directory).iterdir()), [])

    def test_benchmark_rejects_bad_uuid_before_access(self):
        result = subprocess.run(
            ["sh", str(ROOT / "scripts/benchmark-storage.sh"), "not-a-uuid"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage", result.stderr)

    def test_benchmark_requires_uuid(self):
        result = subprocess.run(
            ["sh", str(ROOT / "scripts/benchmark-storage.sh")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)

    def test_layer_and_target(self):
        layer = (ROOT / "meta-zeronas/conf/layer.conf").read_text()
        image = (ROOT / "meta-zeronas/recipes-core/images/zeronas-image.bb").read_text()
        self.assertIn('LAYERSERIES_COMPAT_zeronas = "wrynose"', layer)
        self.assertIn('COMPATIBLE_MACHINE = "^raspberrypi0-wifi$"', image)
        self.assertIn('IMAGE_ROOTFS_SIZE = "1048576"', image)
        self.assertIsNone(re.search(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", image))


if __name__ == "__main__":
    unittest.main()
