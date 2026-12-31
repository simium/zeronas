# ZeroNAS

A lightweight, headless Linux NAS for the original Raspberry Pi Zero W (ARMv6),
built with Yocto Project 6.0 Wrynose.

**Status:** 0.1.0-dev. The bootstrap image has built and booted on a Pi Zero W;
Wi-Fi, DHCP and SSH public-key access were validated after manual provisioning.
The provisioning image built and mounted the development USB volume.
The new SMB integration is a candidate, pending build and hardware tests.

## Start here

- [Build integration](docs/build.md)
- [Provisioning](docs/provisioning.md)
- [SMB sharing](docs/samba.md)
- [Architecture and safety](docs/architecture.md)
- [Hardware](docs/hardware.md)
- [Recorded validation](docs/validation.md)
- [Roadmap](docs/roadmap.md)

Run the host-side checks with:

```sh
python3 -m unittest discover -s tests -v
```

All original ZeroNAS code is distributed under the MIT license. Upstream
Yocto metadata, packages and firmware retain their respective licenses.
