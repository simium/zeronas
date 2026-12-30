# Recorded validation

Evidence: developer's serial-console output, 2026-12-30. These tests were
performed on the existing Poky 6.0.5 image, Linux 6.18.33, systemd 259.5,
on raspberrypi0-wifi; **not** on the new ZeroNAS image.

| Test | Result |
| --- | --- |
| USB OTG and mass storage | PASS |
| GPT and ext4 recognition | PASS |
| Manual UUID-based mount | PASS |
| Boot mount at 10-second timeout | FAIL: systemd UUID device job timed out |
| Boot mount at 60-second timeout | PASS: one reboot |
| Data persistence across reboot | PASS: marker file |
| Boot and Wi-Fi with drive absent | PASS: login and network accessible; final post-timeout system state not captured |
| Underlying mount point mode 000 | PASS |
| USB insertion after boot | PASS: kernel detected storage |
| Manual mount after insertion | PASS: marker retained |
| Automatic hotplug mounting | Not implemented |
| New ZeroNAS image | Not built or booted |
| Samba, network throughput and service fail-closed behaviour | Not tested |

## Local I/O baseline

SanDisk Cruzer Facet, ext4, 128 MiB sequential operations:

| Operation | Measured wall time | Throughput |
| --- | ---: | ---: |
| Write including sync | 31.384 s | 4.08 MiB/s |
| Read after dropping kernel caches | 5.903 s | 21.68 MiB/s |
| 4 MiB random data SHA-256 comparison | Matching | PASS |

This is a preliminary check, not an endurance test or full media scan.
The manual hotplug mount includes operator delay and is not an automatic
mount latency measurement. The production HDD and network have no measured
performance yet.

The USB drive enumerated at approximately 4.32 seconds and its partition
appeared at 5.75 seconds during the failing boot, but userspace UUID
readiness did not meet the configured timeout.

## Repeating the benchmark

On the target, with the intended ext4 volume already mounted at /srv/nas:

```sh
sh scripts/benchmark-storage.sh YOUR_EXT4_UUID --drop-caches
```

Replace YOUR_EXT4_UUID with the filesystem UUID shown by blkid. The script
checks the mount and UUID before creating a uniquely named temporary
directory on the data volume. It writes 128 MiB and then 4 MiB of random
data. The optional switch requires root and drops system-wide filesystem
caches; use it only on an idle development system. Without it, reads may be
cached. Do not disconnect the drive while testing. The revised script has
host-side syntax and argument tests only, not a target benchmark run.
