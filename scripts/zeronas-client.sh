#!/bin/bash
# SPDX-License-Identifier: MIT
set +x
set -eu
usage() { echo "Usage: $0 ssh|check|benchmark|network NAS_IP" >&2; exit 2; }
[ "$#" -eq 2 ] || usage
action=$1
host=$2
case "$host" in ''|-*|*[!0-9A-Za-z.-]*) usage ;; esac
share="//$host/data"
script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
# No inherited password variables, especially for the negative access check.
unset PASSWD PASSWD_FILE PASSWD_FD password
prompt_password() {
    [ -t 0 ] || { echo 'Run SMB tests interactively in a terminal.' >&2; exit 1; }
    IFS= read -r -s -p 'SMB password for nas: ' password || exit 1
    printf '\n' >&2
    [ -n "$password" ] || { echo 'Empty password refused.' >&2; exit 1; }
    trap 'unset password' EXIT
}
smb_auth() {
    # Anonymous memfd is reopenable; Samba may read credentials several
    # times. No named password file or password in argv/environment.
    printf '%s\n' "$password" | python3 "$script_dir/smbclient-private.py" "$@"
}
case "$action" in
    ssh)
        exec ssh -i "${ZERONAS_SSH_KEY:-$HOME/.ssh/id_ed25519_zeronas}" \
            -o IdentitiesOnly=yes -o BatchMode=yes \
            -o "UserKnownHostsFile=$HOME/.ssh/known_hosts_zeronas" \
            "root@$host" 'hostname; cat /etc/os-release' ;;
    check)
        prompt_password
        smb_auth -L "$host" -U nas
        smb_auth "$share" -U nas -c 'ls'
        if result=$(smbclient "$share" -N -c 'ls' 2>&1); then
            printf '%s\n' "$result"
            echo 'ERROR: Anonymous data share access succeeded.' >&2
            exit 1
        fi
        printf '%s\n' "$result"
        if ! printf '%s\n' "$result" | grep -Eq 'NT_STATUS_(ACCESS_DENIED|LOGON_FAILURE)'; then
            echo 'ERROR: Anonymous denial not established (unexpected client failure).' >&2
            exit 1
        fi
        echo 'Anonymous data share access denied: PASS' ;;
    benchmark)
        prompt_password
        dir=$(mktemp -d "${TMPDIR:-/tmp}/zeronas-test.XXXXXXXX")
        echo "Local test directory: $dir"
        cd "$dir"
        # Unique random remote filename, no real data or overwrite of known files.
        remote="$(basename "$dir").bin"
        echo "Remote test filename: $remote"
        dd if=/dev/urandom of=upload.bin bs=1M count=128
        smb_auth "$share" -U nas -c 'ls'
        printf 'Confirm remote name does not exist [y/N]: '
        read -r answer
        [ "$answer" = y ] || exit 1
        smb_auth "$share" -U nas -c "put upload.bin $remote"
        smb_auth "$share" -U nas -c "get $remote download.bin"
        sha256sum upload.bin download.bin
        cmp upload.bin download.bin || { echo 'Integrity check failed; retaining files.' >&2; exit 1; }
        echo 'Integrity: PASS'
        smb_auth "$share" -U nas -c "del $remote"
        echo "Local test files retained at $dir until you remove them." ;;
    network)
        iperf3 -c "$host" -t 30
        iperf3 -c "$host" -t 30 -R ;;
    *) usage ;;
esac
