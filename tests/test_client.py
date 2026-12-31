"""Host simulated client tests: no network or real credentials."""
import os
from pathlib import Path
import pty
import subprocess
import tempfile
import unittest

from test_admin import generator

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/zeronas-client.sh"
FAKE = "fake-SMB-password=only-test"
STUB = """#!/usr/bin/env python3
import os, sys
if "-N" in sys.argv:
    assert not any(key in os.environ for key in ("PASSWD", "PASSWD_FILE", "PASSWD_FD"))
    print(os.environ["MOCK_ANON"])
    sys.exit(0 if os.environ["MOCK_ANON"] == "anonymous succeeded" else 1)
assert "PASSWD_FD" not in os.environ and "PASSWD" not in os.environ
path = os.environ["PASSWD_FILE"]
assert path.startswith("/proc/self/fd/")
assert os.stat(path).st_mode & 0o777 == 0o600
assert "fake-SMB-password=only-test" not in " ".join(sys.argv)
assert "fake-SMB-password=only-test" not in str(os.environ)
for _ in range(3):
    with open(path, "rb") as handle:
        assert handle.read() == b"fake-SMB-password=only-test\\n"
print("authenticated mock")
"""


class ClientTests(unittest.TestCase):
    def run_check(self, anonymous_result):
        with tempfile.TemporaryDirectory() as directory:
            stub = Path(directory) / "smbclient"
            stub.write_text(STUB)
            stub.chmod(0o755)
            master, slave = pty.openpty()
            try:
                # The dummy input is queued on a disposable pseudoterminal.
                os.write(master, (FAKE + "\n").encode())
                result = subprocess.run(
                    ["bash", str(SCRIPT), "check", "test-nas"],
                    stdin=slave, capture_output=True, text=True, timeout=10,
                    env={**os.environ, "PATH": directory + os.pathsep + os.environ["PATH"],
                         "MOCK_ANON": anonymous_result},
                )
                return result
            finally:
                os.close(master)
                os.close(slave)

    def test_reopenable_password_and_denial(self):
        result = self.run_check("tree connect failed: NT_STATUS_ACCESS_DENIED")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("authenticated mock"), 2)
        self.assertIn("denied: PASS", result.stdout)
        self.assertNotIn(FAKE, result.stdout + result.stderr)

    def test_network_failure_is_not_denial(self):
        result = self.run_check("NT_STATUS_CONNECTION_REFUSED")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("denial not established", result.stderr)

    def test_anonymous_success_is_failure(self):
        result = self.run_check("anonymous succeeded")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("access succeeded", result.stderr)

    def test_helper_rejects_empty_or_multiline_input(self):
        helper = ROOT / "scripts/smbclient-private.py"
        for data in ("", "\n", "one\ntwo\n"):
            result = subprocess.run(
                ["python3", str(helper), "-L", "test-nas"],
                input=data, capture_output=True, text=True, timeout=5,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("one nonempty password line", result.stderr)

    def test_helper_exec_error_is_redacted(self):
        helper = ROOT / "scripts/smbclient-private.py"
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [os.sys.executable, str(helper), "-L", "test-nas"],
                input=FAKE + "\n", capture_output=True, text=True, timeout=5,
                env={**os.environ, "PATH": directory},
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn(FAKE, result.stderr + result.stdout)
            self.assertIn("Cannot execute smbclient", result.stderr)

    def test_safe_password_errors(self):
        for password, confirm, message in (
            ("test", "different", "do not match"),
            ("too-short", "too-short", "at least 12"),
            ("x" * 129, "x" * 129, "128 bytes"),
            ("fake-password\t", "fake-password\t", "control characters"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(generator.ConfigError, message):
                    generator.validate_smb_password(password, confirm)
        generator.validate_smb_password(FAKE, FAKE)
