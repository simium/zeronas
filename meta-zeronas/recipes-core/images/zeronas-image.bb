# SPDX-License-Identifier: MIT
SUMMARY = "ZeroNAS development base image for Raspberry Pi Zero W"
LICENSE = "MIT"

require recipes-core/images/core-image-minimal.bb

COMPATIBLE_MACHINE = "^raspberrypi0-wifi$"
IMAGE_FEATURES += "ssh-server-openssh"
IMAGE_ROOTFS_SIZE = "1048576"

# Explicitly carry over networking packages from the validated IoT configuration.
IMAGE_INSTALL:append = " \
    wpa-supplicant \
    systemd-networkd \
    linux-firmware-rpidistro-bcm43430 \
    kernel-module-brcmfmac \
    kernel-module-brcmfmac-cyw \
    kmod \
    iproute2 \
    iproute2-ss \
    usbutils \
    util-linux-blkid \
    util-linux-lsblk \
    e2fsprogs-e2fsck \
    dosfstools \
    wireless-regdb \
    iperf3 \
    rsync \
    smartmontools \
    zeronas-network \
    zeronas-storage \
    zeronas-samba \
    zeronas-guide \
    zeronas-admin \
"

# Samba starts only after explicit provisioning. Hotplug requests the configured mount only.
# Never bake in a storage UUID or credentials.
