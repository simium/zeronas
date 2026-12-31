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

## Next milestones

1. Close the manual reconnection and graceful mount-stop lifecycle tests;
   verify wrong-volume rejection and explicit anonymous/invalid-user tests.
2. Resolve the Samba security update requirement before production use.
3. Validate the 0.2.0-dev UUID-gated automatic hotplug candidate on hardware,
   including safe service stop on device loss (implementation and host tests
   complete, target testing pending).
4. Test the WD My Passport with appropriate external USB power; add disk
   health checks, longer transfer tests and backup workflows.
5. Lightweight administration interface.

No future milestone is considered complete until supported by actual tests.
