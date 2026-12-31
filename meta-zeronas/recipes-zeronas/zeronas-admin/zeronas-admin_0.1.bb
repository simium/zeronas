# SPDX-License-Identifier: MIT
SUMMARY = "ZeroNAS local operator commands and private data provisioning"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
SRC_URI = "file://zeronas-admin"
S = "${UNPACKDIR}"
RDEPENDS:${PN} = "zeronas-network zeronas-storage zeronas-samba openssh-keygen iproute2 iproute2-ss usbutils util-linux-lsblk util-linux-blkid iperf3 systemd"
do_install() {
    install -d ${D}${sbindir}
    install -m 0755 ${UNPACKDIR}/zeronas-admin ${D}${sbindir}/
}
