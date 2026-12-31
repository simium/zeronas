# SPDX-License-Identifier: MIT
SUMMARY = "ZeroNAS authenticated, mount-gated standalone SMB sharing"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
SRC_URI = "file://smb.conf file://zeronas-smb.service file://zeronas-samba"
S = "${UNPACKDIR}"
inherit systemd useradd

RDEPENDS:${PN} = "samba-base samba-server samba-common zeronas-storage systemd util-linux-blkid"
USERADD_PACKAGES = "${PN}"
GROUPADD_PARAM:${PN} = "--system zeronas"
USERADD_PARAM:${PN} = "--system --no-create-home --home-dir /nonexistent --shell /bin/false --gid zeronas nas"

SYSTEMD_SERVICE:${PN} = "zeronas-smb.service"
SYSTEMD_AUTO_ENABLE:${PN} = "disable"

do_install() {
    install -d -m 0755 ${D}${sysconfdir}/zeronas ${D}${sbindir} ${D}${systemd_system_unitdir}
    install -d -m 0700 ${D}${sysconfdir}/zeronas/samba/private
    install -d -m 0755 ${D}${sysconfdir}/zeronas/samba/state
    install -m 0644 ${UNPACKDIR}/smb.conf ${D}${sysconfdir}/zeronas/smb.conf
    install -m 0644 ${UNPACKDIR}/zeronas-smb.service ${D}${systemd_system_unitdir}/
    install -m 0755 ${UNPACKDIR}/zeronas-samba ${D}${sbindir}/
    # Mask other stock listeners, even if a package preset or manual start
    # attempts to activate them on a ZeroNAS image.
    install -d -m 0755 ${D}${sysconfdir}/systemd/system
    for service in smb nmb winbind ctdb samba-ad-dc samba-bgqd; do
        ln -s /dev/null ${D}${sysconfdir}/systemd/system/$service.service
    done
}
FILES:${PN} += "${sysconfdir}/zeronas ${sysconfdir}/systemd/system"
CONFFILES:${PN} = "${sysconfdir}/zeronas/smb.conf"
