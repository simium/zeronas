# ZeroNAS

A lightweight, headless Linux NAS for the original Raspberry Pi Zero W (ARMv6),
built with Yocto Project 6.0 Wrynose.

**Status:** bootstrap / 0.1.0-dev. The existing Poky image has been used to
validate USB storage. The new ZeroNAS image has not yet been parsed, built or
booted. No SMB service is included in this bootstrap.

## Start here

- [Build integration](docs/build.md)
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
