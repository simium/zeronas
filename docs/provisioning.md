# Provisioning a ZeroNAS development device

PR #2 packages the generic DHCP configuration and adds interactive utilities.
These new recipes have not yet been built or tested on the Pi. Keep serial
access and the existing working image until they have been validated.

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
restriction on root and is not sufficient to make future Samba safe.

For a fresh image without configured storage, no mount is attempted. With
configured storage absent, the boot is expected to proceed while the
optional mount job waits; this needs target verification. Hotplug detection
followed by manual mount remains the supported approach for now. Automatic
hotplug activation remains separate work; see the Samba-specific guide.

If migrating a manual /srv/nas fstab entry, back up /etc/fstab, unmount the
volume, and remove only that manual entry before invoking the tool.

Preview the generated entry without changes:

```sh
zeronas-storage render YOUR_EXT4_UUID < /etc/fstab
```

Do not redirect the preview to /etc/fstab itself; use configure for verified
and atomic provisioning.
