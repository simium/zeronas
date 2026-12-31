# SPDX-License-Identifier: MIT
SUMMARY = "ZeroNAS UUID-based external ext4 storage provisioning"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
SRC_URI = "file://zeronas-storage file://zeronas-device"
S = "${UNPACKDIR}"
RDEPENDS:${PN} = "util-linux-blkid util-linux-fsck e2fsprogs-e2fsck systemd udev"

do_install() {
    install -d -m 0755 ${D}${sbindir}
    install -d -m 0000 ${D}/srv/nas
    install -m 0755 ${UNPACKDIR}/zeronas-storage ${D}${sbindir}/
    install -m 0755 ${UNPACKDIR}/zeronas-device ${D}${sbindir}/
}
FILES:${PN} += "/srv/nas"
