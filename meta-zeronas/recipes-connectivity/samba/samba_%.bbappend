# SPDX-License-Identifier: MIT
# Leave stock behaviour unchanged for other distributions sharing this layer.
# ZeroNAS starts only its own gated SMB service.
SYSTEMD_AUTO_ENABLE:samba-base = "${@'disable' if d.getVar('DISTRO') == 'zeronas' else 'enable'}"
SYSTEMD_AUTO_ENABLE:winbind = "${@'disable' if d.getVar('DISTRO') == 'zeronas' else 'enable'}"
SYSTEMD_AUTO_ENABLE:ctdb = "${@'disable' if d.getVar('DISTRO') == 'zeronas' else 'enable'}"
