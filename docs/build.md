# Integrate with an existing Yocto workspace

This is a candidate build configuration, not a validated BitBake build.
The reference checkout uses standalone BitBake and OpenEmbedded-Core,
meta-yocto, meta-raspberrypi and meta-openembedded (meta-oe, meta-python,
meta-networking). The exact checked-out revisions reported by the developer
are recorded in revisions.lock.

From an initialized workspace, run the read-only revision checker:

```sh
bash /path/to/zeronas/scripts/check-revisions.sh ~/dev/yocto-rpi
```

It will not fetch, switch branches, or change existing repositories.

Create a **separate build directory** to avoid modifying the original IoT
configuration. On the host, from the existing workspace root:

```sh
source layers/openembedded-core/oe-init-build-env build-zeronas
```

Copy or adapt the upstream layer paths from the existing build's
conf/bblayers.conf and add the absolute path to this project's meta-zeronas
using bitbake-layers add-layer. Keep the existing download and sstate
directories if desired. Set the following in the new conf/local.conf:

```bitbake
MACHINE = "raspberrypi0-wifi"
DISTRO = "zeronas"
INIT_MANAGER = "systemd"
PACKAGE_CLASSES = "package_ipk"
DL_DIR = "${TOPDIR}/../downloads"
SSTATE_DIR = "${TOPDIR}/../sstate-cache"
ENABLE_UART = "1"
IMAGE_FSTYPES = "wic.bz2 wic.bmap"
EXTRA_IMAGE_FEATURES = ""
LICENSE_FLAGS_ACCEPTED:append = " synaptics-killswitch"
BBMULTICONFIG = "zeronas"
```

Copy config/zeronas.conf.example to conf/multiconfig/zeronas.conf.
Do not copy an empty ROOT_HASH or credentials from the prior local.conf.
Provision a strong root credential or approved local administrator and SSH
public key through private build-time or local provisioning configuration.
Do not enable debug-tweaks. Provision Wi-Fi credentials privately; the
image does not include them. Keep serial access for recovery.

```sh
bitbake-layers show-layers
bitbake-layers show-recipes zeronas-image
bitbake-layers show-recipes samba
bitbake -n mc:zeronas:zeronas-image
bitbake mc:zeronas:zeronas-image
```

The existing Poky configuration reported Samba 4.23.11 skipped because
PAM was missing; the new distro enables PAM, but this needs a local
BitBake check. The bootstrap image deliberately does not install Samba.
Verify all package providers, image size, boot, Wi-Fi and SSH on the target.
The planned minimum rootfs size is 1 GiB. Keep the original media and build
until the new image is validated.

## Prototype storage configuration

On the target, obtain the intended ext4 filesystem UUID with blkid.
With the volume unmounted, create /srv/nas and set its mode to 000.
Add this entry once to /etc/fstab, replacing the placeholder with your
actual UUID:

```fstab
UUID=<filesystem-uuid> /srv/nas ext4 defaults,noatime,nofail,x-systemd.device-timeout=60s 0 2
```

Reload systemd and start srv-nas.mount. Verify the actual mounted device with
/proc/mounts and blkid before writing. Do not mount by filesystem label alone
or run any formatting commands. This is manual provisioning; a future
recipe will implement it. Automatic hotplug activation is not yet included.
