# Hardware

- Original Raspberry Pi Zero W v1.1 (ARMv6, 512 MB nominal RAM).
- 4 GB microSD; original root filesystem measured 235.7 MiB, rebuilt ZeroNAS
  development root filesystem reported approximately 1.2 GiB.
- 3.3 V TTL serial console, 115200 baud, 8N1; cross TX/RX and connect
  ground only. Power the Pi independently.
- Micro-USB OTG adapter into the USB data port.
- Development: SanDisk Cruzer Facet 32 GB, GPT, one ext4 partition,
  label ZERONAS_DATA, about 29.2 GiB available after formatting.
- Planned production: WD My Passport 1 TB, externally powered USB hub.
  This HDD has not been validated on the Pi. Avoid hubs that backfeed
  the Pi's USB data port.

Do not remove mounted storage. Stop clients and services, unmount the
volume successfully and use a clean shutdown where appropriate.
