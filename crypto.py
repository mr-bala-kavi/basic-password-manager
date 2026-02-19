"""
crypto.py — Master password hashing and vault encryption/decryption.

Uses PBKDF2-HMAC-SHA256 for key derivation and Fernet (AES-128-CBC) for
symmetric encryption of the vault payload.
"""

import base64
import hashlib
import os

from cryptography.fernet import Fernet, InvalidToken

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
SALT_LENGTH = 32          # 256-bit random salt
PBKDF2_ITERATIONS = 480_000  # High but practical on desktop Python

# ---------------------------------------------------------------------------
# Key derivation
# ---------------------------------------------------------------------------

def _derive_key(master_password: str, salt: bytes) -> bytes:
    """Derive a 32-byte key from *master_password* using PBKDF2-HMAC-SHA256."""
    raw = hashlib.pbkdf2_hmac(
        "sha256",
        master_password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    # Fernet requires a url-safe base64-encoded 32-byte key
    return base64.urlsafe_b64encode(raw)


def derive_key(master_password: str, salt: bytes) -> bytes:
    """Public wrapper around the key derivation function."""
    return _derive_key(master_password, salt)


def generate_salt() -> bytes:
    """Return a cryptographically random salt."""
    return os.urandom(SALT_LENGTH)

# ---------------------------------------------------------------------------
# Master password verification helpers
# ---------------------------------------------------------------------------

def hash_master_password(master_password: str) -> tuple[bytes, bytes]:
    """Hash *master_password* and return ``(salt, derived_key)``."""
    salt = generate_salt()
    key = _derive_key(master_password, salt)
    return salt, key


def verify_master_password(master_password: str, salt: bytes, expected_key: bytes) -> bool:
    """Return ``True`` if *master_password* produces *expected_key* with *salt*."""
    return _derive_key(master_password, salt) == expected_key

# ---------------------------------------------------------------------------
# Vault encryption / decryption
# ---------------------------------------------------------------------------

def encrypt_vault(plaintext: str, key: bytes) -> bytes:
    """Encrypt *plaintext* (JSON string) using Fernet with *key*."""
    f = Fernet(key)
    return f.encrypt(plaintext.encode("utf-8"))


def decrypt_vault(ciphertext: bytes, key: bytes) -> str:
    """Decrypt *ciphertext* back to a plaintext string.

    Raises ``InvalidToken`` if the key is wrong or data is corrupted.
    """
    f = Fernet(key)
    return f.decrypt(ciphertext).decode("utf-8")
