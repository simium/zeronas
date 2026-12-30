# SPDX-License-Identifier: MIT
SUMMARY = "ZeroNAS generic Wi-Fi client configuration and provisioning"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
SRC_URI = "file://25-wlan0.network file://zeronas-wifi-setup"
S = "${UNPACKDIR}"
RDEPENDS:${PN} = "wpa-supplicant wpa-supplicant-passphrase systemd"

do_install() {
    install -d -m 0755 ${D}${sysconfdir}/systemd/network ${D}${sbindir}
    install -m 0644 ${UNPACKDIR}/25-wlan0.network ${D}${sysconfdir}/systemd/network/
    install -m 0755 ${UNPACKDIR}/zeronas-wifi-setup ${D}${sbindir}/
}
CONFFILES:${PN} = "${sysconfdir}/systemd/network/25-wlan0.network"
FILES:${PN} += "${sysconfdir}/systemd/network/25-wlan0.network"
