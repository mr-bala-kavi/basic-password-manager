"""
vault.py — Vault data model and encrypted file I/O.

The vault file layout (binary):

    [4 bytes: salt length][salt][encrypted JSON payload]

The JSON payload is a dict:
    {
        "entries": [ ... ],
        "version": 1
    }
"""

import json
import os
import time
import uuid
from pathlib import Path

from crypto import derive_key, generate_salt, encrypt_vault, decrypt_vault

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------
DEFAULT_VAULT_DIR = Path.home() / ".passvault"
DEFAULT_VAULT_FILE = DEFAULT_VAULT_DIR / "vault.enc"

VAULT_VERSION = 1

# ---------------------------------------------------------------------------
# Entry helpers
# ---------------------------------------------------------------------------

def new_entry(site: str, username: str, password: str, notes: str = "") -> dict:
    """Create a new password entry dict."""
    now = time.time()
    return {
        "id": uuid.uuid4().hex,
        "site": site,
        "username": username,
        "password": password,
        "notes": notes,
        "created": now,
        "modified": now,
    }

# ---------------------------------------------------------------------------
# Save / Load
# ---------------------------------------------------------------------------

def save_vault(entries: list[dict], master_password: str, path: Path | None = None) -> None:
    """Encrypt and persist *entries* to disk.

    A fresh salt is generated on every save so the ciphertext is never reused.
    """
    path = path or DEFAULT_VAULT_FILE
    path.parent.mkdir(parents=True, exist_ok=True)

    salt = generate_salt()
    key = derive_key(master_password, salt)

    payload = json.dumps({"entries": entries, "version": VAULT_VERSION})
    ciphertext = encrypt_vault(payload, key)

    # Write salt length (4 bytes, big-endian) + salt + ciphertext
    with open(path, "wb") as f:
        f.write(len(salt).to_bytes(4, "big"))
        f.write(salt)
        f.write(ciphertext)


def load_vault(master_password: str, path: Path | None = None) -> list[dict]:
    """Load and decrypt the vault.  Returns the list of entry dicts.

    Raises ``FileNotFoundError`` if the vault file does not exist.
    Raises ``cryptography.fernet.InvalidToken`` if the master password is wrong.
    """
    path = path or DEFAULT_VAULT_FILE

    with open(path, "rb") as f:
        salt_len = int.from_bytes(f.read(4), "big")
        salt = f.read(salt_len)
        ciphertext = f.read()

    key = derive_key(master_password, salt)
    plaintext = decrypt_vault(ciphertext, key)
    data = json.loads(plaintext)
    return data.get("entries", [])


def vault_exists(path: Path | None = None) -> bool:
    """Return ``True`` if a vault file exists at *path*."""
    path = path or DEFAULT_VAULT_FILE
    return path.is_file()
