# 🔐 PassVault — Password Manager

A secure desktop password manager built with Python and Tkinter.

## Features

| Feature | Description |
|---|---|
| 🔒 **AES Encryption** | Vault encrypted with Fernet (AES-128-CBC) using a PBKDF2-derived key |
| 🔑 **Master Password** | Single master password protects all entries |
| ⚡ **Password Generator** | Cryptographically secure generator with configurable length & character sets |
| 📋 **Clipboard Copy** | One-click copy with auto-clear after 15 seconds |
| 🔍 **Search** | Instant filtering by site or username |
| 🌙 **Dark Theme** | Modern dark UI with accent colours |

## Quick Start

```bash
# 1  Install the dependency
pip install -r requirements.txt

# 2  Launch
python main.py
```

On first launch you'll be asked to create a master password. All entries are
encrypted and stored in `~/.passvault/vault.enc`.

## Project Structure

```
main.py          → Entry point
gui.py           → Tkinter GUI (login, vault, dialogs)
crypto.py        → PBKDF2 key derivation & Fernet encryption
vault.py         → Encrypted vault file I/O
generator.py     → Secure password generator
requirements.txt → Dependencies
```

## Security Notes

- Master password is **never stored** — only the derived key is used at runtime.
- A fresh 256-bit salt is generated on every save.
- PBKDF2 uses **600 000 iterations** (OWASP 2024 recommendation).
- Clipboard is automatically cleared after 15 seconds.
