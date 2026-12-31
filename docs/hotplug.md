# Automatic USB hotplug (0.2.0-dev candidate)

## Design

A late udev rule (90-zeronas-hotplug.rules) identifies USB-backed ext4
SCSI-style block devices (`sd*` on the supported Pi). It uses the systemd
tag and SYSTEMD_WANTS to request `zeronas-hotplug@<kernel-name>.service`.
The service has no install target or unconditional boot enablement; it is
started by device discovery (including coldplug), bound to and ordered
after the event's device unit.
It is a short-lived oneshot and does not poll, run a long-lived udev worker,
or modify SYSTEMD_READY. The normal UUID-based boot mount still exists.

The service uses the same managed-fstab UUID parser as Samba, with the
additional requirement that the mount options and fsck fields match the
safe policy produced by zeronas-storage configure. It checks the real block
node, exact UUID symlink target, UUID, ext4 type and USB sysfs ancestry.
An absent, unconfigured, unrelated or already mounted device is ignored,
including the selected volume mounted at a different mountpoint.
It also requires the unmounted mountpoint to be a real, empty mode-000
directory. It does not write user data, format disks, provision credentials,
or start Samba directly. It requests `srv-nas.mount` via a non-blocking
systemctl call; systemd still performs filesystem checks and controls the
mount/service lifecycle. Only an already enabled ZeroNAS SMB service is
pulled in by the mount, with its existing pre-start and launch checks.

SYSTEMD_WANTS acts when the tagged device first becomes active; it does not
continually restart an explicitly stopped mount while the disk stays active.
See https://www.freedesktop.org/software/systemd/man/latest/systemd.device.html.
Configuration with a disk already attached still requires a manual initial
mount. Reconnection means a real removal/add event, not merely a simulated
change event. A failed mount is not automatically retried in a loop; inspect
logs and use `systemctl start srv-nas.mount` after resolving the cause.

This mechanism identifies volumes by UUID, not a cryptographic disk identity.
Do not connect two volumes with duplicate/cloned filesystem UUIDs. The
operating system and root account remain trusted. The 0.3.0-dev image passed a normal reboot with attached storage; this does
not prove hotplug event recovery or loss handling. Use isolated development
hardware and only disposable data.

## Target acceptance checks

These are instructions, not completed hardware tests. Use the SanDisk test
volume and serial access; never disconnect mounted production storage.

1. Build `mc:zeronas:zeronas-image`, check the manifest, flash a spare
   microSD and boot with the intended USB attached. Verify `VERSION_ID` is
   `0.2.0-dev`, `0.3.0-dev`, or `0.3.0`, as appropriate. Provision Wi-Fi, storage and Samba as in the guides. The first
   mount is manual. Check the installed rule, service and helper:

   ```sh
   command -v zeronas-hotplug
   systemctl cat zeronas-hotplug@.service
   zeronas-device hotplug-uuid < /etc/fstab
   systemctl is-active srv-nas.mount zeronas-smb.service
   ```

2. Confirm cold boot with storage and authenticated SMB access; upload a
   uniquely named disposable file and retain its local checksum.
3. Close all remote clients, then stop the mount. Verify *both* mount and
   Samba stop and TCP 445 is absent before disconnecting. If unmount fails,
   investigate busy clients rather than unplugging the drive.

   ```sh
   sync
   systemctl stop srv-nas.mount
   systemctl is-active srv-nas.mount zeronas-smb.service
   grep ' /srv/nas ' /proc/mounts || true
   ss -lntp | grep ':445' || true
   ls -ld /srv/nas
   ls -la /srv/nas
   ```

   Both units must be inactive, no mount/445 listener, and the underlying
   mountpoint must be empty with mode 000. While the disk remains attached,
   verify the mount stays stopped (no polling or unwanted restart).
4. Disconnect the unmounted test volume. If available, connect an unrelated
   distinct-UUID USB test disk, verify no NAS mount or SMB listener appears,
   and remove it safely. No formatting is required. Also verify boot of the
   configured device without storage retains normal administration and no
   SMB listener.
5. Reconnect the configured test disk. Do not manually start the mount or
   SMB service during this test. Allow udev, fsck and mount jobs to finish.

   ```sh
   udevadm settle
   lsblk -f
   systemctl status srv-nas.mount zeronas-smb.service --no-pager
   journalctl -b -u 'zeronas-hotplug@*.service' --no-pager
   journalctl -b -u srv-nas.mount -u zeronas-smb.service --no-pager
   ss -lntp | grep ':445'
   df -h /srv/nas
   ```

   Both units should become active automatically if SMB had been provisioned
   and enabled. Download the earlier test file over authenticated SMB and
   verify its checksum against the local original. Repeat the stop/remove/add
   cycle to detect stale jobs. Check that disabling Samba persists through
   mount recovery; manually re-enable when ready. An intentionally disabled
   SMB service must not be started by the hotplug helper.
6. Separately evaluate any abrupt device loss only with sacrificial media and
   disposable data, never during an important write. The existing mount/device
   BindsTo and service/mount BindsTo are intended to stop SMB on loss; no clean
   filesystem outcome or live loss recovery is guaranteed. If the device is
   unexpectedly lost, inspect logs and verify filesystem health before reuse.

## Troubleshooting

If `zeronas-device hotplug-uuid < /etc/fstab` fails, the managed fstab entry
may predate device binding or have changed options. With clients stopped and
storage unmounted, rerun `zeronas-storage configure YOUR_EXT4_UUID`, then
manually mount. This requires the intended USB volume to be attached and
never formats it. Do not manually alter options to bypass the strict check.
Inspect `udevadm info --query=property --name=/dev/sda1` (substitute the actual
node), the instance journal, mount journal and failed units. A successful
hotplug helper log means a mount was requested, not that mount/Samba succeeded.
