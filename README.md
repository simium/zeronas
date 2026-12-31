# ZeroNAS

A lightweight, headless Linux NAS for the original Raspberry Pi Zero W (ARMv6),
built with Yocto Project 6.0 Wrynose.

**Status:** 0.3.0-dev, Samba security update candidate (BitBake and target validation pending).
The 0.2.0-dev automatic USB hotplug implementation is retained; the developer
reported that the image appears to work, but detailed lifecycle results are pending.
The previous 0.1.0-dev rebuilt image has demonstrated authenticated SMB transfers, byte-for-byte data integrity,
automatic Wi-Fi/storage/Samba startup across reboot, and safe boot without
external storage on the original Pi Zero W. Automatic recovery after
reconnection, graceful unmount lifecycle and production readiness require
target validation.
Use disposable test data on an isolated development network until the
[Samba security update candidate](docs/security-update.md) is built and validated.

## Start here

On the target, view the packaged offline operator guide with
`cat /usr/share/zeronas/README` (included by the `zeronas-guide` package).

- [Automated operator commands and private configuration](docs/operator-automation.md)
- [Offline operator guide](meta-zeronas/recipes-zeronas/zeronas-guide/files/README)
- [Build integration](docs/build.md)
- [Provisioning](docs/provisioning.md)
- [SMB sharing](docs/samba.md)
- [Samba security update candidate](docs/security-update.md)
- [Architecture and safety](docs/architecture.md)
- [Hardware](docs/hardware.md)
- [Recorded validation](docs/validation.md)
- [Roadmap](docs/roadmap.md)
- [Development release notes](docs/releases/v0.1.0-dev.md)
- [Hotplug design and target acceptance checks](docs/hotplug.md)

Run the host-side checks with:

```sh
python3 -m unittest discover -s tests -v
```

All original ZeroNAS code is distributed under the MIT license. Upstream
Yocto metadata, packages and firmware retain their respective licenses.
