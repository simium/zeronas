# Provisioning a ZeroNAS development device

PR #2 packages the generic DHCP configuration and interactive utilities.
The Pi has demonstrated Wi-Fi, DHCP, storage mounting and authenticated SMB
on the rebuilt development image. Keep serial access for recovery.

## Network

Run from the serial console as root, using the regulatory country where the
device operates (ES is an example):

```sh
zeronas-wifi-setup ES
systemctl enable --now wpa_supplicant@wlan0.service
systemctl restart wpa_supplicant@wlan0.service
networkctl reload
networkctl reconfigure wlan0
wpa_cli -i wlan0 status
networkctl status wlan0
ip -4 addr show wlan0
```

The SSID and password are entered interactively; the resulting configuration
contains a derived PSK, not the plaintext password comment. Treat this file
as a credential. It is installed mode 0600; generic networkd configuration
is installed mode 0644. The tool does not restart networking automatically.
Do not publish Wi-Fi credentials or build-time administrator secrets.

For SSH, install a trusted administrator's public key in the account's
authorized_keys file via serial, then check the server host key fingerprint
via the same serial console before accepting it on the client. A successful
BatchMode SSH connection confirms key authentication.

## Storage

Use a prepared ext4 USB partition. The tool never formats disks and accepts
only an explicit filesystem UUID for a currently attached USB-backed
partition. It refuses already-mounted volumes and existing unmanaged
/srv/nas fstab entries. Stop storage consumers and unmount before changing
the configuration; do not hot-unplug mounted storage.

```sh
lsblk -f
blkid
zeronas-storage configure YOUR_EXT4_UUID
systemctl start srv-nas.mount
systemctl is-active srv-nas.mount
df -h /srv/nas
```

Replace YOUR_EXT4_UUID with the actual filesystem UUID. The command modifies
/etc/fstab atomically, retaining its original permissions, and adds a managed
entry with nofail, noatime, a 60-second timeout, an explicit dependency on the backing device, and filesystem check pass 2.
Repeated provisioning replaces its own entry; unrelated lines are preserved.
The mountpoint is restricted to mode 000 when unmounted. This is not a
restriction on root and is not sufficient on its own to gate Samba safely.

For a fresh image without configured storage, no mount is attempted. With
configured storage absent, boot proceeded normally after the optional mount
job failed its dependency: the mount and Samba remained inactive and the
underlying mode-000 directory was empty. Wi-Fi remained available. Manual
mount after reconnection remains the fallback procedure. The 0.2.0-dev
image adds UUID-gated automatic hotplug activation, still pending target
validation. An already attached disk is not automatically re-triggered by
configuration; use the explicit initial mount command above. See
[hotplug design and acceptance checks](hotplug.md).

If migrating a manual /srv/nas fstab entry, back up /etc/fstab, unmount the
volume, and remove only that manual entry before invoking the tool.

Preview the generated entry without changes:

```sh
zeronas-storage render YOUR_EXT4_UUID < /etc/fstab
```

Do not redirect the preview to /etc/fstab itself; use configure for verified
and atomic provisioning.
