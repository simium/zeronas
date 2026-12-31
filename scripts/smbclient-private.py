#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run smbclient with a reopenable, anonymous Linux credential file."""
import os
import sys


def main():
    if len(sys.argv) < 2:
        print("Usage: smbclient-private.py SMBCLIENT_ARGS...", file=sys.stderr)
        return 2
    # Called by the interactive wrapper. Never take the password from argv
    # or inherited environment variables.
    password = sys.stdin.buffer.read(4097)
    if (len(password) < 2 or len(password) > 4096
            or not password.endswith(b"\n")
            or b"\n" in password[:-1] or b"\x00" in password):
        print("ERROR: Expected one nonempty password line on stdin.", file=sys.stderr)
        return 1
    env = os.environ.copy()
    for name in ("PASSWD", "PASSWD_FD", "PASSWD_FILE"):
        env.pop(name, None)
    fd = None
    try:
        # Samba may parse credentials more than once. PASSWD_FILE reopens
        # this anonymous memfd on each read, unlike a consumable pipe.
        fd = os.memfd_create("zeronas-smb", os.MFD_CLOEXEC)
        os.fchmod(fd, 0o600)
        if os.write(fd, password) != len(password):
            raise OSError("short credential write")
        os.lseek(fd, 0, os.SEEK_SET)
        env["PASSWD_FILE"] = f"/proc/self/fd/{fd}"
        os.set_inheritable(fd, True)
        # Replacing the helper means no separate credential-file cleanup
        # process; the descriptor disappears when smbclient exits.
        os.execvpe("smbclient", ["smbclient", *sys.argv[1:]], env)
    except (OSError, AttributeError):
        print("ERROR: Cannot execute smbclient with anonymous Linux credential file.", file=sys.stderr)
        return 1
    finally:
        if fd is not None:
            os.close(fd)


if __name__ == "__main__":
    sys.exit(main())
