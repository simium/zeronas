# Operator automation

The new `zeronas-admin` tool calls the same storage and SMB guards as the
manual operator guide. The developer reported working provisioning and
confirmed authenticated SMB, transfer integrity and reboot on 0.3.0-dev.
Exact release image and full lifecycle tests are pending. Use disposable
test storage until the remaining acceptance checks pass.

## 1. Prepare private configuration on the laptop

From the repository, run:

```sh
python3 scripts/make-private-config.py
```

The interactive generator asks for country, Wi-Fi SSID/passphrase, the
prepared ext4 filesystem UUID, a separate SMB password and optionally
the path of an existing SSH PUBLIC key. Create a key using the manual
guide if needed. No private SSH key or Linux root password is needed.
The generator creates `~/.config/zeronas/zeronas-private.conf` with
mode 0600, refuses to overwrite an existing file, and prints only its path.
It derives a WPA2 PSK locally, so the raw Wi-Fi passphrase is not stored.

The file is **private data**, not a shell script. Each field occupies exactly
one line, split at the first equals sign, with no quoting or escaping.
The PSK is equivalent to a Wi-Fi credential, and SMB_PASSWORD is plaintext.
Keep it outside the repository, in private local storage or an encrypted
backup. Never paste it into chat, issue trackers, CI logs or a shell prompt.
Do not enable serial logging, terminal local echo, shell tracing or clipboard
sync/history while importing. The serial connection must be trusted.

## 2. Import and provision (target serial console)

After logging in as root via serial, type:

```sh
zeronas-admin import-config
```

Wait for the prompt, open the private file in a local editor, paste its
contents into the serial terminal (with final newline), then press Ctrl-D.
The helper disables terminal echo, validates a temporary file, and installs
it at /root/zeronas-private.conf with mode 0600 only on successful validation.
A previous valid config is replaced only by an explicit successful import.
A terminal emulator with local echo or logging could still record it.
If echo remains off after an interrupted import, type `stty echo` and Enter.
Clear the clipboard afterwards.

```sh
zeronas-admin validate-config
zeronas-admin provision
zeronas-admin status
zeronas-admin fingerprints
```

Provisioning explicitly configures/mounts the selected USB ext4 volume,
adds the optional public key without replacing other keys, configures Wi-Fi
and waits for IPv4, then sets up and enables the authenticated SMB share.
Use serial and stop clients first; Wi-Fi may disconnect briefly. If a
step fails, later steps are not run; earlier completed actions remain.
The script does not format storage, switch a different configured UUID,
reset an existing Samba password, or change the root password. Do not
keep plaintext SMB credentials on the Pi longer than needed:

```sh
rm -f /root/zeronas-private.conf
```

Standard unlinking is not guaranteed secure erase on flash media; keep the
original file privately on the laptop for subsequent reflashes. Wi-Fi PSK
and Samba passdb remain in their normal protected OS locations.

## 3. Individual commands and diagnostics

```sh
zeronas-admin storage
zeronas-admin ssh
zeronas-admin wifi
zeronas-admin smb
zeronas-admin status
zeronas-admin diagnostics
zeronas-admin fingerprints
```

The first four commands read the private file (or an explicitly supplied
mode-0600 path). All fields must be present, even for one step. If using
a previously provisioned share, the current SMB password stays unchanged.
For password rotation, conflicting storage entries or an inconsistent
passdb, use the manual instructions rather than bypassing safety checks.
An empty SSH_PUBLIC_KEY field intentionally skips key installation.

```sh
# Close remote clients before stopping, do not unplug if any check fails.
zeronas-admin stop
# Manual recovery after reconnecting, not an automatic hotplug test:
zeronas-admin start
```

Start does not enable a disabled SMB service. Stop leaves enablement intact.
Status does not print passwords, PSKs or the private config, and distinguishes
an unmounted NAS from root filesystem capacity. Diagnostic output can still
contain device identifiers, IPs and other local information.

## 4. Laptop-side checks

Verify the SSH host key fingerprint through serial before accepting a new
key using the manual guide. The client script does not disable host key
checking. Substitute the current NAS IP; do not commit it.

```sh
NAS_IP=REPLACE_WITH_NAS_IPV4
scripts/zeronas-client.sh ssh "$NAS_IP"
scripts/zeronas-client.sh check "$NAS_IP"
scripts/zeronas-client.sh benchmark "$NAS_IP"
```

The SMB commands prompt once per execution. The wrapper supplies each
smbclient invocation with a reopenable Linux memfd (an anonymous file
descriptor) via PASSWD_FILE=/proc/self/fd/N. No named password file,
command-line password or password-valued environment variable is used.
The descriptor closes when smbclient exits. This requires Python 3 on
Linux with memfd_create and /proc; the client may re-read the credential.
See
https://www.samba.org/samba/docs/current/man-html/smbclient.1.html.
The benchmark uses random disposable
128 MiB data, confirms the remote filename with the operator, compares data
and deletes only the generated remote file after a successful comparison.
The local files are retained. The negative test requires an explicit access
or logon denial and fails on network errors or successful anonymous listing.
Test other invalid credentials separately. These updated client wrappers have host mock tests including multiple
opens of the credential; real client regression remains pending.

For the network benchmark, start `zeronas-admin network-test` on the Pi
and `scripts/zeronas-client.sh network "$NAS_IP"` on the laptop. Stop the
server with Ctrl-C on the isolated LAN. Keep SMART, unmounted filesystem
checks, manual service recovery, and explicit shutdown in the manual guide.
