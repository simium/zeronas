"""Host-only checks of Samba provisioning parsing and service configuration."""
import configparser
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
FILES = ROOT / "meta-zeronas/recipes-zeronas/zeronas-samba/files"
SCRIPT = FILES / "zeronas-samba"
DEVICE_FILES = FILES.parent.parent / "zeronas-storage/files"
UUID = "12345678-1234-1234-1234-123456789abc"
ENTRY = f"UUID={UUID} /srv/nas ext4 defaults,noatime,nofail,x-systemd.device-timeout=60s,x-systemd.device-bound 0 2 # zeronas-managed\n"


def parse(data):
    return subprocess.run(["sh", str(SCRIPT), "configured-uuid"],
                          input=data, capture_output=True, text=True,
                          env={**os.environ, "PATH": str(DEVICE_FILES) + os.pathsep + os.environ["PATH"]})


class SambaTests(unittest.TestCase):
    def test_shell_syntax(self):
        subprocess.run(["sh", "-n", str(SCRIPT)], check=True)

    def test_managed_uuid(self):
        r = parse("# comment\n/dev/root / ext4 defaults 1 1\n" + ENTRY)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, UUID + "\n")

    def test_refuses_unmanaged_or_ambiguous(self):
        for data in ("", ENTRY * 2, ENTRY.split(" #")[0],
                     ENTRY.replace("ext4", "vfat"),
                     ENTRY.replace(UUID, "bad"),
                     ENTRY + ENTRY.split(" #")[0]):
            with self.subTest(data=data):
                self.assertNotEqual(parse(data).returncode, 0)

    def test_smb_conf_policy(self):
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read(FILES / "smb.conf")
        self.assertEqual(set(cfg.sections()), {"global", "data"})
        self.assertEqual(cfg["data"]["path"], "/srv/nas/data")
        self.assertEqual(cfg["data"]["valid users"], "nas")
        self.assertEqual(cfg["data"]["guest ok"], "no")
        self.assertEqual(cfg["data"]["invalid users"], "root")
        self.assertEqual(cfg["global"]["server min protocol"], "SMB2_02")
        self.assertEqual(cfg["global"]["server signing"], "mandatory")
        self.assertEqual(cfg["global"]["smb ports"], "445")
        self.assertEqual(cfg["global"]["map to guest"], "Never")

    def test_service_mount_guard_and_enablement(self):
        unit = configparser.ConfigParser(interpolation=None)
        unit.optionxform = str
        unit.read(FILES / "zeronas-smb.service")
        self.assertIn("srv-nas.mount", unit["Unit"]["BindsTo"].split())
        self.assertIn("srv-nas.mount", unit["Unit"]["After"].split())
        self.assertEqual(unit["Unit"]["ConditionPathIsMountPoint"], "/srv/nas")
        self.assertEqual(unit["Service"]["ExecStartPre"], "/usr/bin/env zeronas-samba check")
        self.assertEqual(unit["Install"]["WantedBy"], "srv-nas.mount")
        recipe = (FILES.parent / "zeronas-samba_0.1.bb").read_text()
        self.assertIn('SYSTEMD_AUTO_ENABLE:${PN} = "disable"', recipe)
        self.assertIn("ln -s /dev/null", recipe)
        self.assertIn("--shell /bin/false", recipe)

    def test_setup_runtime_directory_without_install(self):
        script = SCRIPT.read_text()
        self.assertNotIn("install -d", script)
        self.assertIn('[ ! -L /run/zeronas-samba ]', script)
        self.assertIn("mkdir -p -m 0700 /run/zeronas-samba", script)
        self.assertIn("chmod 0700 /run/zeronas-samba", script)

    def test_setup_creation_relative(self):
        script = SCRIPT.read_text()
        self.assertIn("cd /srv/nas", script)
        self.assertIn("mkdir -m 0770 data", script)
        self.assertNotIn("mkdir -m 0770 /srv/nas/data", script)


if __name__ == "__main__":
    unittest.main()
