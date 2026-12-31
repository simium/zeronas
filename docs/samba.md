# Authenticated SMB sharing

PR #3 and its compatibility hotfix integrate the pinned Wrynose Samba recipe.
The developer validated authenticated transfers, reboot persistence and safe
boot without the external disk on the rebuilt image. Mounted-device loss,
graceful unmount, recovery after reconnection and explicit negative access
matrix tests remain outstanding. Samba must remain disabled until explicit
provisioning. The earlier development build used the pinned 4.23.11
recipe. The 0.3.0-dev candidate updates Samba to 4.23.15 and talloc to
2.6.0 using distro-specific appends; see [security update](security-update.md).
The developer booted the updated image and verified authentication, anonymous
share denial, 128 MiB transfer integrity and reboot persistence. Full storage
lifecycle, exact release image validation and production security review remain
open. Only test on an isolated trusted development network. See https://www.samba.org/samba/security/.

## Build and inspect

In the ZeroNAS build environment, verify the pinned recipe metadata, run the
dry run and build. Inspect the package manifest for zeronas-samba, samba-base
and samba-server. Check that the actual target supplies smbd, smbpasswd,
testparm and pdbedit. These utilities were used in the prototype provisioning workflow; repeat
checks when changing the pinned packages or building for another target.

The stock SMB, NetBIOS, AD/DC, cluster and winbind units are masked by the
ZeroNAS package. The Samba recipe override disables upstream service
auto-enablement for DISTRO=zeronas. Only zeronas-smb.service should listen
on TCP 445 after explicit provisioning. No automatic discovery via NetBIOS
or AD is offered.

## Configure and start

Provision the USB volume and mount it first; see provisioning.md. On PR #3,
re-run storage configuration with the disk unmounted to add
x-systemd.device-bound to an fstab entry created by an earlier release.
Do not start Samba until the USB drive is mounted, the UUID matches and the
volume is readable/writable.

```sh
zeronas-storage configure YOUR_EXT4_UUID
systemctl start srv-nas.mount
zeronas-samba setup
testparm -s /etc/zeronas/smb.conf
systemctl enable --now zeronas-smb.service
systemctl status zeronas-smb.service
ss -lntp
```

The setup creates only a dedicated data directory relative to the verified
mounted USB filesystem, if absent, sets its owner to nas:zeronas, and
prompts for a password in the terminal. It refuses to modify the ownership
of an existing directory. If reusing an existing share with different
numeric IDs, inspect ownership and resolve it deliberately; do not
recursively chown an unknown disk. The system account is non-login. SMB
credentials live in a TDB on the OS filesystem, not the USB share. Back up
credentials privately or reprovision after reflashing. No default password
or real storage UUID is included.

The share is `data`, available as smb://DEVICE_IP/data. Use the nas
account, not root. SMB1, anonymous/guest access, printing and stock
NetBIOS listeners are disabled; SMB signing is required. This is a local
network service; do not forward Internet ports.

## Acceptance tests

On the NAS, check the reported mounted device matches blkid, confirm stock
services are masked and that only the dedicated listener is running.
From an Ubuntu client with smbclient installed, use a small disposable file:

```sh
printf 'ZeroNAS test\n' > /tmp/zeronas-test.txt
smbclient //DEVICE_IP/data -U nas -c 'put /tmp/zeronas-test.txt .zeronas-test.txt; get .zeronas-test.txt /tmp/zeronas-result.txt; del .zeronas-test.txt'
cmp /tmp/zeronas-test.txt /tmp/zeronas-result.txt
smbclient //DEVICE_IP/data -N -c ls
```

Replace DEVICE_IP with the target IP. The last command must fail to access
the share without credentials. Verify root and wrong passwords fail too.
Repeat after reboot with the USB volume attached. Stop active clients
before running the following destructive-to-sessions (not data) tests:

- Stop srv-nas.mount using systemctl and verify zeronas-smb.service stops.
- Boot with the storage disconnected; verify normal administration,
  no listener on 445 and failure to start the share.
- Check the underlying /srv/nas is mode 000 and empty, with no data
  directory created on the root filesystem.
- Reconnect intended USB and start srv-nas.mount manually; verify SMB
  recovers only when the intended UUID and authentication are valid.
- With a different test ext4 disk attached, confirm startup is refused.
- Test transfer performance and integrity using disposable data.

Never unplug mounted storage during normal operation. Abrupt physical loss
is not guaranteed to be clean; the device binding and service dependency
are intended to stop the server but must be verified on a sacrificial
development disk, not production data. The mountpoint permission and lack
of a fallback data directory are defense in depth, not a sandbox against
host root. The 0.2.0-dev candidate adds [automatic hotplug activation](hotplug.md);
its real-device lifecycle remains to be verified.
