# Integrate with an existing Yocto workspace

The initial ZeroNAS image and the subsequent network/storage and Samba images
have built and booted successfully. The developer reported a successful rebuild
and deployment after PR #4, followed by SMB throughput and lifecycle tests.
See [recorded validation](validation.md) for the scope of the evidence.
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

The ZeroNAS distro enables PAM; the developer confirmed the pinned
Samba 4.23.11 recipe is available. The 0.3.0 development release retains the 0.3.0-dev override of the
effective source versions to Samba 4.23.15 and talloc 2.6.0 only for ZeroNAS.
Follow the [security update validation steps](security-update.md) before building.
The development image installs the
standalone SMB integration, disabled until explicitly provisioned. See
[samba.md](samba.md), including remaining validation and security constraints.
Verify all package providers, image size, boot, Wi-Fi and SSH on the target.
The planned minimum rootfs size is 1 GiB. Keep the original media and build
until the new image is validated.

## Provisioning

See [network and storage provisioning](provisioning.md). No credentials or
storage UUIDs are included in the image.

The image also installs the `zeronas-guide` package, which contains the
operator guide at `/usr/share/zeronas/README`. This plain-text runbook is
installed in the minimal image without requiring optional documentation
packages or Internet access.
