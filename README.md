# ZeroNAS

A lightweight, headless Linux NAS for the original Raspberry Pi Zero W (ARMv6),
built with Yocto Project 6.0 Wrynose.

**Status:** 0.3.0 development release preparation. The 0.3.0-dev
image demonstrated automated provisioning, Samba 4.23.15 authenticated
sharing, anonymous data-share denial, 128 MiB transfer integrity and reboot
persistence on the original Pi Zero W. See the [validation record](docs/validation.md).
The final 0.3.0 image and updated client scripts still need target/client
verification. Graceful stop/start, wrong-volume and full hotplug lifecycle
checks remain open. Use disposable test data on an isolated development
network; this is not a production security or endurance certification.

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
- [Development release notes](docs/releases/v0.3.0.md)
- [Earlier release notes](docs/releases/v0.1.0-dev.md)
- [Hotplug design and target acceptance checks](docs/hotplug.md)

Run the host-side checks with:

```sh
python3 -m unittest discover -s tests -v
```

All original ZeroNAS code is distributed under the MIT license. Upstream
Yocto metadata, packages and firmware retain their respective licenses.
