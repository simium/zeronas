# SPDX-License-Identifier: MIT
# Samba 4.23.15 requires talloc >= 2.6.0.
PV:zeronas = "2.6.0"
S:zeronas = "${UNPACKDIR}/talloc-${PV}"
FILESEXTRAPATHS:prepend:zeronas := "${THISDIR}/files:"

SRC_URI:remove:zeronas = " \
    https://www.samba.org/ftp/talloc/talloc-${PV}.tar.gz \
    file://0001-talloc-Add-configure-options-for-packages.patch \
"
SRC_URI:append:zeronas = " \
    https://download.samba.org/pub/talloc/talloc-2.6.0.tar.gz;name=zeronas_talloc \
    file://0001-talloc-2.6.0-rebase-configure-options.patch \
"
SRC_URI[zeronas_talloc.sha256sum] = "26e4cfaaf37ef924b453079fcc08ef5deb612caf6579b11fe29ebedd6f60d93d"
