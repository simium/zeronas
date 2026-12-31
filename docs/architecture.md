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

The ZeroNAS SMB service is ordered after and bound to the mount,
validates the intended device before starting and should stop on mount loss.
The storage mount is explicitly bound to its block device. The data
subdirectory is created only on the verified disk and the service must not
expose or write to the underlying microSD directory. Boot without storage has demonstrated these fail-closed properties for the
absent-at-boot case. Graceful unmount and runtime mount loss still require
separate verification. Authentication is mandatory, guest access is
disabled, and SMB must not be exposed to the Internet.
The runtime configuration tool writes a managed fstab entry after verifying
the attached ext4 device and its physical USB sysfs ancestry; the rebuilt image was used successfully for mounted-storage SMB tests,
although standalone helper output was not supplied.
The 0.2.0-dev hotplug candidate uses udev/systemd event activation rather
than polling. A short-lived service accepts only a matching managed ext4 USB
volume on an unmounted, empty and protected mountpoint, then asks systemd
to start the existing mount. It never starts Samba directly; existing mount
dependencies and credential checks remain responsible for SMB activation.
See [hotplug design and acceptance checks](hotplug.md). Runtime behaviour
is not yet verified on target.

Use one separate build multiconfig and share existing downloads and sstate.
No kernel overrides are currently needed: USB mass storage, GPT recognition
and ext4 were demonstrated on the existing image.

A single disk is storage, not redundancy. Keep separate backups.
