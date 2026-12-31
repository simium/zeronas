#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu

usage() {
    echo "Usage: $0 FILESYSTEM_UUID [--drop-caches]" >&2
    exit 2
}

[ "$#" -ge 1 ] && [ "$#" -le 2 ] || usage
uuid=$1
printf '%s\n' "$uuid" | grep -Eq '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$' || usage
[ "$#" -eq 1 ] || [ "$2" = "--drop-caches" ] || usage
drop_caches=${2:-}
mount_path=/srv/nas

if [ -n "$drop_caches" ] && [ "$(id -u)" -ne 0 ]; then
    echo "ERROR: --drop-caches requires root." >&2
    exit 1
fi

# Hold a working directory on the mounted filesystem; never write via an
# absolute mount path after verification. Do not create the mount directory.
if ! cd "$mount_path"; then
    echo "ERROR: NAS directory unavailable." >&2
    exit 1
fi
dev=$(awk '$2 == "/srv/nas" && $3 == "ext4" {print $1; exit}' /proc/mounts)
if [ -z "$dev" ]; then
    echo "ERROR: NAS is not mounted as ext4." >&2
    exit 1
fi
if ! blkid "$dev" | grep -Fq " UUID=\"$uuid\""; then
    echo "ERROR: unexpected storage UUID." >&2
    exit 1
fi

# Encode the kernel block device number without GNU-only stat %r.
# Keep this script standalone for the original Poky image as well.
dev=$(readlink -f "$dev") || exit 1
[ -b "$dev" ] || { echo "ERROR: expected block device absent." >&2; exit 1; }
devnum=$(cat "/sys/class/block/${dev##*/}/dev") || exit 1
block_device=$(printf '%s\n' "$devnum" | awk -F: '
    NF == 2 && $1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/ &&
    $1 <= 4095 && $2 <= 1048575 {
        value = $1 * 256 + ($2 % 256) + int($2 / 256) * 1048576
        ok=1
    }
    END {
        if (NR != 1 || !ok) exit 1
        printf "%.0f\n", value
    }
') || exit 1
if ! cwd_device=$(stat -c '%d' .) || [ "$cwd_device" != "$block_device" ]; then
    echo "ERROR: working directory does not belong to expected block device." >&2
    exit 1
fi

tmp=$(mktemp -d .zeronas-benchmark.XXXXXX)
file="$tmp/payload"
cleanup() {
    rm -f -- "$file"
    rmdir -- "$tmp"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
flush_cache() {
    sync
    if [ -n "$drop_caches" ]; then
        echo 3 > /proc/sys/vm/drop_caches
    fi
}

echo "=== Write: 128 MiB, including sync ==="
time sh -c 'dd if=/dev/zero of="$1" bs=1M count=128 && sync' sh "$file"
echo "=== Read: 128 MiB ==="
if [ -z "$drop_caches" ]; then
    echo "Note: filesystem cache is not dropped; read may be cached."
fi
flush_cache
time dd if="$file" of=/dev/null bs=1M

echo "=== Integrity: 4 MiB ==="
dd if=/dev/urandom of="$file" bs=1M count=4
expected=$(sha256sum "$file" | awk '{print $1}')
flush_cache
actual=$(sha256sum "$file" | awk '{print $1}')
printf 'Expected: %s\nActual:   %s\n' "$expected" "$actual"
[ -n "$expected" ] && [ "$expected" = "$actual" ] || {
    echo "Integrity: FAIL" >&2
    exit 1
}
echo "Integrity: PASS"
