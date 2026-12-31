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
| New ZeroNAS image | Outside this prototype test (see below) |
| Samba, network throughput and service fail-closed behaviour | Not tested on Poky |

## Local I/O baseline

SanDisk Cruzer Facet, ext4, 128 MiB sequential operations:

| Operation | Measured wall time | Throughput |
| --- | ---: | ---: |
| Write including sync | 31.384 s | 4.08 MiB/s |
| Read after dropping kernel caches | 5.903 s | 21.68 MiB/s |
| 4 MiB random data SHA-256 comparison | Matching | PASS |

This is a preliminary check, not an endurance test or full media scan.
The manual hotplug mount includes operator delay and is not an automatic
mount latency measurement. The production HDD has no measured performance yet. Network results on
ZeroNAS are recorded below.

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


## ZeroNAS bootstrap image: December 30–31, 2026

Developer reports confirm a successful BitBake build and boot of
ZeroNAS 0.1.0-dev, Wrynose, ARMv6, Linux 6.18.33. Serial root login
succeeded; systemctl --failed showed zero units. Root filesystem size
was 1.2 GiB with about 1 GiB available. RAM was approximately 425 MiB total,
28 MiB used and 364 MiB available before network services were configured.

The external USB volume was detected and its ext4 UUID recognized, but not
mounted by the bootstrap image. Wi-Fi authentication, DHCP IPv4 routing and
SSH public-key authentication (BatchMode=yes) succeeded after private manual
provisioning. A networkd configuration initially failed due to file
permissions; correcting the directory to 0755 and the network file to 0644
resolved it. The device clock initially differed from the host; dates here
refer to the developer's session rather than the target's journal clock.

| TCP direction | Recorded throughput | Duration | Evidence |
| --- | ---: | ---: | --- |
| Laptop to Pi | 54.7 Mbit/s (6.52 MiB/s) | 8.77 s | Sender, 236 retransmissions |
| Pi to laptop | 43.3 Mbit/s (5.16 MiB/s) | 8.50 s | Receiver |

Both runs were interrupted before the requested 30 seconds; the opposite
endpoint summaries were unavailable. These are preliminary TCP figures,
not measured SMB throughput. The revised provisioning recipes, automatic
mount under the new image, and Samba have not yet been tested on hardware.


## PR #2 image build and storage

Developer reports confirm successful target image compilation (5,114
attempted tasks, 5,064 reused, no failures). Manifest included
zeronas-network 0.1, zeronas-storage 0.1, iproute2-ss 6.19.0.
On the updated image srv-nas.mount was active, /dev/sda1 was mounted
at /srv/nas with 29.2 GiB available, and the original marker survived.
Automatic mount after a reboot, missing-device lifecycle of this updated
image and repeated SSH provisioning remain to be confirmed.

## PR #3 candidate

The developer confirmed the pinned Samba 4.23.11 recipe is available with
systemd and PAM enabled by the distro. Stock systemd services in samba-base
are nmb.service, smb.service and samba-bgqd.service; winbind and ctdb have
their own packages. The new package and service lifecycle are not yet built
or tested on target. See the Samba-specific acceptance tests.


## PR #3 image runtime findings and PR #4 hotfix

The Samba-enabled image built (5,542 tasks, 5,083 reused) and booted.
No systemd units failed; Samba 4.23.11 reported its version, stock smb/nmb
services were masked, and zeronas-smb.service was disabled before setup as
intended. Rootfs usage was 210.4 MiB and available RAM about 364 MiB at idle.
Initial USB provisioning failed because the partition was not identified
through udev ID_BUS. Subsequently the intended USB volume was mounted,
its old marker file was readable, and testparm parsed the share config.
testparm warned about missing runtime directories before provisioning and
state-directory mode. Samba setup stopped at the device-number guard:
mountinfo and sysfs both reported 8:1, and BusyBox stat reported filesystem
device number 2049 but returned the literal r for the unsupported %r format.

The hotfix replaces the GNU-only conversion with Linux device-number
encoding and verifies actual sysfs USB ancestry, resolves smbd through
PATH, and gives Samba state directory mode 0755 while keeping private
credentials mode 0700. These fixes have host tests but have not yet been
built or run on target. Authenticated transfers and failure lifecycle
tests remain pending.
A temporary on-device fix to the device number check allowed setup to
reach runtime directory creation, where the minimal image reported
`install: not found`. The hotfix now uses mkdir and chmod instead, keeping
mode 0700 and rejecting a runtime-directory symlink. The revised setup
has not yet been validated on target.

### First authenticated SMB transfer (2026-12-31)

On the PR #3 image with temporary runtime patches for BusyBox device-number
conversion and directory creation, the developer successfully provisioned the
nas Samba user and enabled zeronas-smb.service. From a ThinkPad, smbclient
listed the data and IPC$ shares (SMB1 disabled) and connected to the data
share as nas. The developer reported that file transfer and integrity
verification worked. Exact transfer times and checksums were not supplied.
The runtime directory mode warnings did not prevent direct authenticated
access. This is a functional prototype result, not validation of a rebuilt
PR #4 image. Reboot persistence, failure lifecycle, throughput and the full
PR #4 recipe build and target validation are still pending.

### SMB throughput and integrity (2026-12-31)

Same manually patched PR #3 image, Pi Zero W v1.1, SanDisk Cruzer Facet
32 GB ext4 USB drive, and ThinkPad client via the local Wi-Fi network.
One 128 MiB (134217728-byte) random payload was uploaded and downloaded
using authenticated smbclient sessions.

| Direction | Client-reported rate | Approximate MiB/s |
| --- | ---: | ---: |
| Upload | 3895.0 kB/s (client displayed kb/s) | 3.80 |
| Download | 3568.0 KiloBytes/sec | 3.48 |

Approximate conversion assumes the customary 1024-byte units in the SMB
client output. No repeated runs, cache flush, or CPU utilization readings
were reported. These are end-to-end transfer rates, not sustained physical
disk rates. Both files had SHA-256
`df40f194b1dca7ff421b374acdbd8b99bcb658d3de278157d54c68d9d7652900`;
`cmp` also returned success and printed `Integrity: PASS`. Remote test file
cleanup was requested with smbclient del; no error was reported.

PR #4 clean build, fresh-image verification and reboot/failure lifecycle
validation remain pending.

## Rebuilt PR #4 image: December 31, 2026

The developer reported a completed BitBake build and new microSD flash, then
successful authenticated transfers using the same development hardware. No
manual script modifications were reported for this rebuilt image. Detailed
BitBake task counts and standalone USB helper output were not supplied.

| Test | Result |
| --- | --- |
| 128 MiB SMB upload | 3853.5 client-reported kB/s (~3.76 MiB/s) |
| 128 MiB SMB download | 3603.2 client-reported KiloBytes/sec (~3.52 MiB/s) |
| SHA-256 | Both files: `794f7e994fe1a6215656fcf62951bcbb781804ef43c9c49395e204bd922c5343` |
| Byte comparison | PASS |
| Reboot with intended storage | System running, zero failed units |
| Storage mount after reboot | Active, 29.2 GiB filesystem, marker retained |
| Samba after reboot | Enabled and active; TCP 445 on loopback and WLAN |
| Wi-Fi, DHCP after reboot | Active, IPv4 address assigned |
| Persistent credentials and data | Authenticated share listing, original 134217728-byte test file present |
| Boot without external storage | System running, zero failed units, WLAN available |
| Missing-storage mount and Samba | Both inactive; no TCP 445 listener |
| Underlying mountpoint | Mode 000, empty; no fallback data directory |

A download attempt failed with NT_STATUS_LOGON_FAILURE, then a later attempt
succeeded; the cause was not established. The integrity test is a single
round trip, not a sustained workload or cache-controlled benchmark. Reported
idle memory after reboot with storage was 435456 KiB total, 367248 KiB
available and no swap; rootfs without storage was about 1.2 GiB with
212.4 MiB used. On absent-storage boot the mount and SMB start jobs failed
their dependency as intended, without leaving failed units.

The developer accepted this version as a development prototype. No explicit
result was supplied for subsequent manual storage reconnection, graceful
mount stop, abrupt mount loss, wrong-volume rejection or the authentication
negative-test matrix. Those tests remain open. No production HDD tests,
security remediation or long-term endurance validation are claimed.

## PR #6 automatic hotplug candidate (0.2.0-dev)

The 0.1.0-dev evidence above remains the hardware baseline. The candidate
adds a udev rule, short-lived systemd template and shared managed-fstab
parser. On the host, 37 unittest tests pass, including seven new checks
covering matching and rejected events using simulated OS boundaries, strict
managed configuration and unit/rule wiring. Host systemd-analyze verify
and udevadm verify also succeeded (host systemd/udev 257). No real device operations were executed
by those tests. The 0.2.0-dev BitBake build, cold boot, real event dispatch,
automatic recovery, unmount and runtime-loss behaviour remain unverified.
See [hotplug acceptance checks](hotplug.md).

## PRs #8–#9: security update and operator automation (0.3.0-dev)

Developer evidence, 31 December 2026, original Pi Zero W with SanDisk
32 GB USB flash drive (29.2 GiB usable ext4 filesystem):

- BitBake effective versions: Samba 4.23.15, libtalloc 2.6.0, libtevent
  0.17.1 and libtdb 1.4.15. The rebuilt image booted and reported
  ZeroNAS 0.3.0-dev and Samba 4.23.15.
- Developer reported private configuration and automated provisioning
  working; status output showed the expected read/write USB mount,
  enabled/active Samba bound to loopback and WLAN, Wi-Fi DHCP and
  zero failed systemd units.
- Authenticated share enumeration and listing succeeded. The SMB1-disabled
  message was displayed. Anonymous session setup could succeed but the
  data tree connect was rejected with NT_STATUS_ACCESS_DENIED. Wrong
  password attempts returned NT_STATUS_LOGON_FAILURE, and correct
  credentials subsequently succeeded.
- A 128 MiB randomized SMB upload/download round trip succeeded. Uploaded
  and downloaded SHA-256 values matched
  `16b1405808122472ec64343d326678f7016760262f5b48ac5e7f138703d00717`;
  byte comparison reported Integrity: PASS. The test requested deletion
  of the generated remote file, with no error reported.
- A fresh serial login and status after reboot showed the mounted USB disk,
  29.2 GiB total, 256 MiB used, 28.9 GiB available, active/enabled Samba
  4.23.15, WLAN IPv4 via DHCP, no failed units and 367788 KiB available
  of 435456 KiB RAM; no swap.

| SMB round trip | 4.23.11 previous rebuilt prototype | 4.23.15 |
| --- | ---: | ---: |
| Upload client rate | 3853.5 kB/s | 3832.1 kB/s |
| Download client rate | 3603.2 kB/s | 3649.4 kB/s |
| Approximate upload MiB/s | 3.76 | 3.74 |
| Approximate download MiB/s | 3.52 | 3.56 |
| Byte and hash integrity | PASS | PASS |

These are single end-to-end trials with approximate binary unit conversions,
not cache-controlled or repeated physical-disk benchmarks. They show no
evident regression in the measured trial, not statistical equivalence.
The successful cold boot does not by itself establish the hotplug event path.
Explicit graceful stop/start output, wrong-volume and missing-volume
regression, runtime disconnect/reconnection, SSH key login on the latest
image, HDD qualification and endurance/security review remain open.
The 0.3.0 release preparation changes the version and laptop scripts; it
has 53 passing host tests, not a new BitBake or physical-device result.


## Client credential follow-up

With the PR #10 laptop script the developer reported successful SMB share
enumeration and listing and explicit anonymous data-share denial. The actual
smbclient printed repeated "Error reading password from file descriptor 3:
empty password" messages with the single-read pipe. The follow-up replaces
PASSWD_FD with a reopenable Linux memfd accessed through PASSWD_FILE.
55 host tests pass, including mock clients that open/read the credential
three times per invocation and verify no password in argv/environment,
and an anonymous mock that receives no credential. Actual smbclient warning
elimination and transfer regression remain pending; no Pi-side software,
version or build configuration changed in this follow-up.
