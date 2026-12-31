"""Host policy and simulated event-dispatch tests; no real device or systemd access."""
import configparser
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FILES = ROOT / "meta-zeronas/recipes-zeronas/zeronas-storage/files"
HOTPLUG = FILES / "zeronas-hotplug"
DEVICE = FILES / "zeronas-device"
UUID = "12345678-1234-1234-1234-123456789abc"
OTHER = "abcdef01-2345-6789-abcd-ef0123456789"
ENTRY = f"UUID={UUID} /srv/nas ext4 defaults,noatime,nofail,x-systemd.device-timeout=60s,x-systemd.device-bound 0 2 # zeronas-managed\n"


def parse(data):
    return subprocess.run(["sh", str(DEVICE), "hotplug-uuid"], input=data,
                          capture_output=True, text=True)


class HotplugTests(unittest.TestCase):
    def test_strict_managed_config(self):
        r = parse("# test\n/dev/root / ext4 defaults 1 1\n" + ENTRY)
        self.assertEqual((r.returncode, r.stdout), (0, UUID + "\n"))

    def test_wrong_or_unsafe_config(self):
        for data in ("", ENTRY * 2, ENTRY.split(" #")[0],
                     ENTRY.replace("ext4", "vfat"), ENTRY.replace(UUID, "bad"),
                     ENTRY.replace(",x-systemd.device-bound", ""),
                     ENTRY.replace("x-systemd.device-bound", "x-systemd.device-bound=false"),
                     ENTRY.replace("noatime", "noauto"),
                     ENTRY.replace(" 0 2 #", " 0 0 #")):
            with self.subTest(data=data):
                self.assertNotEqual(parse(data).returncode, 0)

    def test_rule_service_and_recipe(self):
        rule = (FILES / "90-zeronas-hotplug.rules").read_text()
        for item in ('SUBSYSTEM=="block"', 'SUBSYSTEMS=="usb"', 'KERNEL=="sd*"',
                     'ENV{ID_FS_TYPE}=="ext4"', 'TAG+="systemd"',
                     'ENV{SYSTEMD_WANTS}+="zeronas-hotplug@%k.service"'):
            self.assertIn(item, rule)
        self.assertNotIn('RUN+=', rule)
        unit = configparser.ConfigParser(interpolation=None)
        unit.optionxform = str
        unit.read(FILES / "zeronas-hotplug@.service")
        self.assertEqual(unit["Unit"]["BindsTo"], "dev-%i.device")
        self.assertEqual(unit["Unit"]["After"], "dev-%i.device")
        self.assertEqual(unit["Service"]["Type"], "oneshot")
        self.assertEqual(unit["Service"]["ExecStart"], "/usr/bin/env zeronas-hotplug %i")
        self.assertNotIn("Install", unit)
        self.assertNotIn("RemainAfterExit", unit["Service"])
        recipe = (FILES.parent / "zeronas-storage_0.1.bb").read_text()
        for name in ("zeronas-hotplug", "90-zeronas-hotplug.rules", "zeronas-hotplug@.service"):
            self.assertIn(f"file://{name}", recipe)
            self.assertIn(f"${{UNPACKDIR}}/{name}", recipe)

    def test_shell_syntax(self):
        for script in (HOTPLUG, DEVICE):
            subprocess.run(["sh", "-n", str(script)], check=True)

    def simulate(self, *, name="sda1", config=ENTRY, link="sda1", event_uuid=UUID,
                 fs_type="ext4", usb=True, mounted=False, mode="0", content=False,
                 exists=True, symlink=False, mounted_elsewhere=False, sysfs=True):
        # Execute a temporary copy of the real shell control flow, replacing
        # fixed OS paths with fixtures and the block-node predicate with a
        # regular-file marker. Stub privileged/device commands. The actual
        # managed-fstab parser is used on the fixture contents.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            dev = root / "dev"
            (dev / "disk/by-uuid").mkdir(parents=True)
            if exists:
                (dev / "sda1").touch()
            (dev / "sdb1").touch()
            (dev / "disk/by-uuid" / UUID).symlink_to(dev / link)
            mount = root / "mount"
            mount.mkdir()
            if content:
                (mount / "unexpected").touch()
            if symlink:
                mount.rename(root / "other")
                mount.symlink_to(root / "other")
            fstab = root / "fstab"
            fstab.write_text(config)
            mountinfo = root / "mountinfo"
            mountinfo.write_text(f"1 0 8:1 / {mount if mounted else root / 'elsewhere'} rw - ext4 /dev/sda1 rw\n" if mounted or mounted_elsewhere else "")
            sysblock = root / "sys/class/block/sda1"
            if sysfs:
                sysblock.mkdir(parents=True)
                (sysblock / "dev").write_text("8:1\n")
            mocked = root / "bin"
            mocked.mkdir()
            scripts = {
                "id": 'printf "0\\n"',
                "blkid": 'case "$2" in UUID) printf "%s\\n" "$EVENT_UUID";; TYPE) printf "%s\\n" "$FS_TYPE";; *) exit 1;; esac',
                "stat": 'printf "%s\\n" "$MODE"',
                "zeronas-device": f'if [ "$1" = usb ]; then [ "$USB" = yes ]; else exec sh "{DEVICE}" "$@"; fi',
                "systemctl": 'printf "%s\\n" "$*" >> "$CALLS"',
            }
            for cmd, body in scripts.items():
                p = mocked / cmd
                p.write_text("#!/bin/sh\n" + body + "\n")
                p.chmod(0o755)
            script = HOTPLUG.read_text().replace('/etc/fstab', str(fstab)).replace('/dev/', str(dev) + '/').replace('/srv/nas', str(mount)).replace('/proc/self/mountinfo', str(mountinfo)).replace('/sys/class/block/', str(root / 'sys/class/block') + '/').replace('[ -b "$dev" ]', '[ -f "$dev" ]')
            test_script = root / "hotplug"
            test_script.write_text(script)
            calls = root / "calls"
            env = {**os.environ, "PATH": str(mocked) + os.pathsep + os.environ["PATH"],
                   "EVENT_UUID": event_uuid, "FS_TYPE": fs_type,
                   "USB": "yes" if usb else "no", "MODE": mode, "CALLS": str(calls)}
            result = subprocess.run(["sh", str(test_script), name], env=env,
                                    capture_output=True, text=True)
            return result, calls.read_text() if calls.exists() else ""

    def test_matching_event_requests_only_mount(self):
        r, calls = self.simulate()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(calls, "--no-block start srv-nas.mount\n")

    def test_irrelevant_and_unsafe_events_do_not_start_units(self):
        for kwargs in ({"config": ""}, {"config": ENTRY * 2}, {"name": "sdb1"},
                       {"link": "sdb1"}, {"event_uuid": OTHER}, {"fs_type": "ntfs"},
                       {"usb": False}, {"mounted": True}, {"mode": "755"},
                       {"content": True}, {"exists": False}, {"symlink": True},
                       {"mounted_elsewhere": True}, {"sysfs": False}):
            with self.subTest(kwargs=kwargs):
                r, calls = self.simulate(**kwargs)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(calls, "", r.stdout)

    def test_invalid_kernel_instance(self):
        for name in ("../sda1", "mmcblk0p2", "sda1\nsdb1", "sd-a", "-sda"):
            with self.subTest(name=name):
                r, calls = self.simulate(name=name)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(calls, "")


if __name__ == "__main__":
    unittest.main()
