# Samba security update (0.3.0-dev / 0.3.0)

The developer reported that BitBake selects the pinned Wrynose
`samba_4.23.11.bb` recipe. Upstream issued security releases
[4.23.14](https://www.samba.org/samba/history/samba-4.23.14.html) and
[4.23.15](https://www.samba.org/samba/history/samba-4.23.15.html)
on 10 and 17 December 2026 respectively. This update targets 4.23.15.

| Package | Locked upstream recipe | ZeroNAS candidate |
| --- | --- | --- |
| Samba | 4.23.11 | 4.23.15 |
| libtalloc | 2.4.4 | 2.6.0 |
| libtevent | 0.17.1 | unchanged |
| libtdb | 1.4.15 | unchanged |

The Samba source declares minimum external versions talloc 2.6.0, tevent
0.17.1 and TDB 1.4.14. Only Samba and talloc need version changes to meet
these constraints. Exact-version appends override the source URL and
package version for DISTRO=zeronas; other distros retain the locked recipe.
The original default source hashes and revisions.lock remain unchanged.
The append filenames deliberately match the locked recipe versions so a
future upstream recipe upgrade requires review.

Official release archives and expected SHA-256 values:
- [Samba 4.23.15](https://download.samba.org/pub/samba/stable/samba-4.23.15.tar.gz):
  `07eb73146d141800df107d389faafbe136cc94576843d266c0c39f38ae02126e`
- [talloc 2.6.0](https://download.samba.org/pub/talloc/talloc-2.6.0.tar.gz):
  `26e4cfaaf37ef924b453079fcc08ef5deb612caf6579b11fe29ebedd6f60d93d`

Expected hashes were cross-checked against FreeBSD ports metadata
([Samba](https://github.com/freebsd/freebsd-ports/blob/main/net/samba423/distinfo),
[talloc](https://github.com/freebsd/freebsd-ports/blob/main/devel/talloc260/distinfo)).
BitBake archive download/checksum verification and independent upstream
signature verification have not been performed in the development workspace.

Patch audit: the first two memset_explicit patches in the locked Samba
recipe are implemented in the new upstream source; the remaining nine
patches applied to the relevant files from the upstream 4.23.15 tag.
The talloc configure-options patch was rebased to retain the upstream
_Static_assert probe, preserving original attribution and upstream licensing.
The rebased patch applied to the relevant 2.6.0 source files after the
remaining upstream patches, both with and without the optional attr patch.
These are source-subset checks, not a BitBake do_patch or compile result.

The developer confirmed effective versions Samba 4.23.15, talloc 2.6.0,
tevent 0.17.1 and TDB 1.4.15, and subsequently booted the 0.3.0-dev image
with Samba 4.23.15 active. See [validation](validation.md) for authenticated
SMB regression and reboot evidence. The exact final release image still
needs validation; independent upstream signature verification was not reported.

## Build acceptance (laptop)

After updating the ZeroNAS checkout, in the existing build-zeronas environment:

```sh
for recipe in samba libtalloc; do
    bitbake -e "mc:zeronas:$recipe" | grep -E '^(FILE|PV|S|SRC_URI|PACKAGECONFIG)='
done
bitbake -c fetch mc:zeronas:libtalloc mc:zeronas:samba
bitbake -c patch mc:zeronas:libtalloc mc:zeronas:samba
bitbake mc:zeronas:zeronas-image
DEPLOY="$PWD/tmp-zeronas/deploy/images/raspberrypi0-wifi"
grep -E '^(samba-base|samba-server|libtalloc) ' \
    "$DEPLOY/zeronas-image-raspberrypi0-wifi.rootfs.manifest"
```

Check the effective sources and versions, and stop on any fetch, patch,
license, configure, compilation or packaging error. Verify the archive
signatures separately using a trusted upstream signing key if available.
Do not update or modify the shared upstream layers to resolve errors.

## Target acceptance

After retaining the working image, flash and provision the new one using
the packaged operator guide. Confirm version, SMB configuration, and
service state:

```sh
cat /etc/os-release
smbd --version
systemctl --failed
systemctl is-active srv-nas.mount zeronas-smb.service
testparm -s /etc/zeronas/smb.conf
ss -lntp
```

Repeat authenticated upload/download and checksum comparison, anonymous and
invalid-credential denial, reboot and safe missing-volume tests, then the
[hotplug lifecycle](hotplug.md) checks. Do not expose TCP 445 to the Internet.
Production readiness is not established by a version bump. Further security
updates and review are still required as applicable.
