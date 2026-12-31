#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Create local provisioning data without exposing Wi-Fi or SMB passwords."""
import argparse
import getpass
import hashlib
import os
from pathlib import Path
import re
import sys
import uuid
import warnings


def derive_psk(ssid: str, password: str) -> str:
    """WPA2-PSK passphrase derivation."""
    ssid_bytes, password_bytes = ssid.encode(), password.encode()
    if not 1 <= len(ssid_bytes) <= 32 or any(c in ssid for c in '"\\'):
        raise ValueError("Unsupported SSID.")
    if not 8 <= len(password_bytes) <= 63 or not all(32 <= ord(c) <= 126 for c in password):
        raise ValueError("Wi-Fi passphrase must be 8–63 printable ASCII characters.")
    return hashlib.pbkdf2_hmac("sha1", password_bytes, ssid_bytes, 4096, 32).hex()


def create_private(path: Path, fields: dict[str, str]) -> None:
    for value in fields.values():
        if any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError("Configuration values must be single lines without controls.")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        os.fchmod(handle.fileno(), 0o600)
        handle.write("# Private ZeroNAS provisioning data. Never commit or share.\n")
        for key, value in fields.items():
            handle.write(f"{key}={value}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path.home() / ".config/zeronas/zeronas-private.conf")
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("Output already exists; choose a different filename or remove it deliberately.")
    if not sys.stdin.isatty():
        parser.error("Run interactively on a trusted laptop terminal.")
    try:
        # Never silently fall back to echoed password input.
        warnings.simplefilter("error", getpass.GetPassWarning)
        country = input("Wi-Fi country [ES]: ").strip() or "ES"
        if not re.fullmatch(r"[A-Z]{2}", country):
            raise ValueError("Use a two-letter uppercase country code.")
        ssid = input("Wi-Fi SSID: ")
        psk = derive_psk(ssid, getpass.getpass("Wi-Fi passphrase: "))
        storage_uuid = str(uuid.UUID(input("USB ext4 filesystem UUID: ").strip()))
        password = getpass.getpass("SMB password (12–128 bytes): ")
        if password != getpass.getpass("Confirm SMB password: "):
            raise ValueError("SMB passwords differ.")
        if len(password) < 12 or len(password.encode()) > 128:
            raise ValueError("SMB password must be 12–128 bytes.")
        keypath = input("SSH public key path (blank to skip): ").strip()
        public_key = Path(keypath).expanduser().read_text().strip() if keypath else ""
        if public_key and not re.match(r"^(ssh-ed25519|ssh-rsa|ecdsa-sha2-nistp256) ", public_key):
            raise ValueError("Expected an SSH public key, not a private key.")
        create_private(args.output.expanduser(), {
            "WIFI_COUNTRY": country, "WIFI_SSID": ssid, "WIFI_PSK": psk,
            "STORAGE_UUID": storage_uuid, "SMB_PASSWORD": password, "SSH_PUBLIC_KEY": public_key,
        })
    except (ValueError, OSError, getpass.GetPassWarning, EOFError) as exc:
        # Avoid displaying values from errors (e.g. invalid user data).
        print("Private config was not generated. Check inputs and output path.", file=sys.stderr)
        return 1
    print(f"Private config saved to {args.output.expanduser()} (mode 0600).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
