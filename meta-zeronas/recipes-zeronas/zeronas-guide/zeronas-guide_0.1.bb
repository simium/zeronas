# SPDX-License-Identifier: MIT
SUMMARY = "Offline ZeroNAS operator guide"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
SRC_URI = "file://README"
S = "${UNPACKDIR}"
inherit allarch

do_install() {
    install -d -m 0755 ${D}${datadir}/zeronas
    install -m 0644 ${UNPACKDIR}/README ${D}${datadir}/zeronas/README
}

# Intentionally outside docdir: keep the offline runbook in the minimal image
# without enabling the optional -doc package split.
FILES:${PN} += "${datadir}/zeronas/README"
