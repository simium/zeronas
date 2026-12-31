# Roadmap

## Validated development prototype (0.1.0-dev)

- [x] Bootstrap layer, original-code MIT license, pinned upstream revisions.
- [x] BitBake build and boot on original Pi Zero W.
- [x] Wi-Fi, DHCP and administrative SSH public-key access on development images.
- [x] Explicit UUID-based ext4 storage configuration and mounting.
- [x] Authenticated SMB file transfers and 128 MiB integrity and throughput tests.
- [x] Automatic Wi-Fi, storage and Samba startup across reboot.
- [x] Safe boot with the external storage absent.

See [validation evidence](validation.md) and [development release notes](releases/v0.1.0-dev.md).

## Next milestones (proposed development sequence)

1. 0.3.0-dev: Samba security update candidate; validate the build, authentication,
   transfer integrity and storage/service lifecycle on the existing USB flash drive.
   Close automatic hotplug, wrong-volume, graceful stop and negative access tests.
2. 0.4.0-dev: rsync, scheduled backup, integrity and recovery workflows using the
   current USB storage. No new hardware is required for these software tasks.
3. Hardware qualification: WD My Passport with an appropriate externally powered
   USB hub, SMART monitoring and extended transfer tests; deferred until available.
4. 0.5.0-dev: lightweight administration interface.
5. 0.6.0-dev: multiple users, share management and access permissions.
6. 0.9.0: release candidate; endurance, power-loss and security review.
7. 1.0.0: stable release only after acceptance criteria are met.

No future milestone is considered complete until supported by actual tests.
