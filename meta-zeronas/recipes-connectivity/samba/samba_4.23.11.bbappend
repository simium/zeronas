# SPDX-License-Identifier: MIT
# Security update candidate for the locked Wrynose recipe only.
# Keep the inherited cross-build options, service policy and remaining patches.
PV:zeronas = "4.23.15"
S:zeronas = "${UNPACKDIR}/samba-${PV}"

# These first two memset_explicit patches are already implemented upstream.
SRC_URI:remove:zeronas = " \
    ${SAMBA_MIRROR}/stable/samba-${PV}.tar.gz \
    file://0001-lib-replace-Implement-memset_explicit.patch \
    file://0002-lib-replace-Add-test-for-memset_explicit.patch \
"
SRC_URI:append:zeronas = " https://download.samba.org/pub/samba/stable/samba-4.23.15.tar.gz;name=zeronas_samba"
# Named checksum leaves the original recipe's default checksum untouched.
SRC_URI[zeronas_samba.sha256sum] = "07eb73146d141800df107d389faafbe136cc94576843d266c0c39f38ae02126e"
