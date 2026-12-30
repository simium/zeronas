#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 YOCTO_WORKSPACE" >&2
    exit 2
fi
project=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
workspace=$1
status=0
while read -r path url branch expected; do
    [ -n "$path" ] || continue
    if ! actual=$(git -C "$workspace/$path" rev-parse HEAD 2>/dev/null); then
        printf 'MISSING %s\n' "$path" >&2
        status=1
    elif [ "$actual" != "$expected" ]; then
        printf 'MISMATCH %s: %s (expected %s)\n' "$path" "$actual" "$expected" >&2
        status=1
    else
        printf 'OK %s %s\n' "$path" "$actual"
    fi
done < "$project/revisions.lock"
exit "$status"
