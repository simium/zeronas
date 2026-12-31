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

1. Close the manual reconnection and graceful mount-stop lifecycle tests;
   verify wrong-volume rejection and explicit anonymous/invalid-user tests.
2. Resolve the Samba security update requirement before production use.
3. Validate the 0.2.0-dev UUID-gated automatic hotplug candidate on hardware,
   including safe service stop on device loss (implementation and host tests
   complete, target testing pending).
4. 0.2.1-dev: operational hardening, offline operator guide installed on
   the device, lifecycle verification and security remediation.
5. 0.3.0-dev: WD My Passport with appropriate external USB power, SMART
   monitoring and extended transfer tests.
6. 0.4.0-dev: rsync, scheduled backup, integrity and recovery workflows.
7. 0.5.0-dev: lightweight administration interface.
8. 0.6.0-dev: multiple users, share management and access permissions.
9. 0.9.0: release candidate; endurance, power-loss and security review.
10. 1.0.0: stable release only after acceptance criteria are met.

No future milestone is considered complete until supported by actual tests.
