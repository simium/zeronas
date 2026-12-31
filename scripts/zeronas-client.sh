#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
usage() { echo "Usage: $0 ssh|check|benchmark|network NAS_IP" >&2; exit 2; }
[ "$#" -eq 2 ] || usage
action=$1
host=$2
case "$host" in ''|-*|*[!0-9A-Za-z.-]*) usage ;; esac
share="//$host/data"
case "$action" in
    ssh)
        exec ssh -i "${ZERONAS_SSH_KEY:-$HOME/.ssh/id_ed25519_zeronas}" \
            -o IdentitiesOnly=yes -o BatchMode=yes \
            -o "UserKnownHostsFile=$HOME/.ssh/known_hosts_zeronas" \
            "root@$host" 'hostname; cat /etc/os-release' ;;
    check)
        smbclient -L "$host" -U nas
        smbclient "$share" -U nas -c 'ls'
        if smbclient "$share" -N -c 'ls'; then
            echo 'ERROR: Anonymous data share access succeeded.' >&2
            exit 1
        fi
        echo 'Anonymous listing did not succeed. Verify error is access denial.' ;;
    benchmark)
        dir=$(mktemp -d "${TMPDIR:-/tmp}/zeronas-test.XXXXXXXX")
        echo "Local test directory: $dir"
        cd "$dir"
        # Unique random remote filename, no real data or overwrite of known files.
        remote="$(basename "$dir").bin"
        echo "Remote test filename: $remote"
        dd if=/dev/urandom of=upload.bin bs=1M count=128
        smbclient "$share" -U nas -c 'ls'
        printf 'Confirm remote name does not exist [y/N]: '
        read -r answer
        [ "$answer" = y ] || exit 1
        smbclient "$share" -U nas -c "put upload.bin $remote"
        smbclient "$share" -U nas -c "get $remote download.bin"
        sha256sum upload.bin download.bin
        cmp upload.bin download.bin || { echo 'Integrity check failed; retaining files.' >&2; exit 1; }
        echo 'Integrity: PASS'
        smbclient "$share" -U nas -c "del $remote"
        echo "Local test files retained at $dir until you remove them." ;;
    network)
        iperf3 -c "$host" -t 30
        iperf3 -c "$host" -t 30 -R ;;
    *) usage ;;
esac
