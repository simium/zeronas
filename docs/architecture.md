# Architecture and safety

The operating system lives on the microSD; user data lives on a separately
provisioned USB ext4 volume. The storage mount is /srv/nas. The user supplies
the filesystem UUID at deployment time. No disk is ever formatted by the
image or its startup services.

Systemd manages mounting, filesystem checks and service dependencies.
The prototype mounts by UUID with a 60-second timeout and nofail; a 10-second
timeout failed during early userspace discovery. The underlying directory
has mode 000 when unmounted. This is only defence in depth, not a guard
against root processes.

Before Samba can be enabled, its services must depend on and be ordered
after the mount, validate the intended device, stop on mount loss, and never
expose or write to the underlying microSD directory. Authentication is
mandatory, guest access is disabled, and SMB is not exposed to the Internet.
The runtime configuration tool writes a managed fstab entry after verifying
the attached ext4 USB device; its target validation remains pending.
A future hotplug design will use udev/systemd activation rather than polling.

Use one separate build multiconfig and share existing downloads and sstate.
No kernel overrides are currently needed: USB mass storage, GPT recognition
and ext4 were demonstrated on the existing image.

A single disk is storage, not redundancy. Keep separate backups.
