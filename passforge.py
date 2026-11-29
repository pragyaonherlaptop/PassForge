#!/usr/bin/env python3
"""
PassForge - Secure Password Generator & Local Password Manager
"""

import os
import json
import secrets
import string
import hashlib
import base64
from getpass import getpass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

VAULT_FILE = "vault.json"
SALT_FILE = "salt.bin"

def derive_key(master_password: str, salt: bytes) -> bytes:
    """Derive a strong encryption key from the master password."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480_000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
    return key

def generate_password(length: int = 16, use_symbols: bool = True) -> str:
    """Generate a strong random password."""
    chars = string.ascii_letters + string.digits
    if use_symbols:
        chars += "!@#$%^&*()-_=+[]{}|;:,.<>?"
    
    # Ensure at least one of each required type
    password = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
    ]
    if use_symbols:
        password.append(secrets.choice("!@#$%^&*()-_=+[]{}|;:,.<>?"))
    
    password += [secrets.choice(chars) for _ in range(length - len(password))]
    secrets.SystemRandom().shuffle(password)
    return "".join(password)

def load_vault(fernet: Fernet) -> dict:
    """Load and decrypt the vault."""
    if not os.path.exists(VAULT_FILE):
        return {}
    
    with open(VAULT_FILE, "rb") as f:
        encrypted_data = f.read()
    
    try:
        decrypted = fernet.decrypt(encrypted_data)
        return json.loads(decrypted.decode())
    except Exception:
        print("\n[!] Wrong master password or corrupted vault!")
        exit(1)

def save_vault(vault: dict, fernet: Fernet):
    """Encrypt and save the vault."""
    data = json.dumps(vault, indent=2).encode()
    encrypted = fernet.encrypt(data)
    with open(VAULT_FILE, "wb") as f:
        f.write(encrypted)

def initialize_or_unlock() -> Fernet:
    """First-time setup or unlock existing vault."""
    if not os.path.exists(SALT_FILE):
        print("=== Welcome to PassForge ===")
        print("First time setup. Create a strong Master Password.\n")
        while True:
            master = getpass("Create Master Password: ")
            confirm = getpass("Confirm Master Password: ")
            if master == confirm and len(master) >= 8:
                break
            print("Passwords don't match or too short (min 8 characters). Try again.\n")
        
        salt = os.urandom(16)
        with open(SALT_FILE, "wb") as f:
            f.write(salt)
        
        key = derive_key(master, salt)
        fernet = Fernet(key)
        save_vault({}, fernet)  # Create empty vault
        print("\n[+] Vault created successfully!\n")
        return fernet
    else:
        with open(SALT_FILE, "rb") as f:
            salt = f.read()
        
        master = getpass("Enter Master Password: ")
        key = derive_key(master, salt)
        return Fernet(key)

def print_menu():
    print("""
┌─────────────────────────────────────┐
│           PassForge Menu            │
├─────────────────────────────────────┤
│  1. Generate Password               │
│  2. Add / Save Password             │
│  3. View All Passwords              │
│  4. Get Password                    │
│  5. Delete Password                 │
│  6. Exit                            │
└─────────────────────────────────────┘
""")

def main():
    fernet = initialize_or_unlock()
    vault = load_vault(fernet)

    while True:
        print_menu()
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            try:
                length = int(input("Password length (default 16): ") or 16)
                use_symbols = input("Include symbols? (Y/n): ").strip().lower() != "n"
                pwd = generate_password(length, use_symbols)
                print(f"\nGenerated Password: {pwd}\n")
            except ValueError:
                print("Invalid length.\n")

        elif choice == "2":
            service = input("Service / Website name: ").strip()
            username = input("Username / Email: ").strip()
            password = input("Password (leave empty to generate): ").strip()
            
            if not password:
                password = generate_password()
                print(f"Generated: {password}")
            
            vault[service.lower()] = {
                "service": service,
                "username": username,
                "password": password
            }
            save_vault(vault, fernet)
            print(f"\n[+] Saved credentials for {service}\n")

        elif choice == "3":
            if not vault:
                print("\nVault is empty.\n")
            else:
                print("\n--- Saved Passwords ---")
                for i, (key, entry) in enumerate(vault.items(), 1):
                    print(f"{i}. {entry['service']}  →  {entry['username']}")
                print()

        elif choice == "4":
            service = input("Enter service name: ").strip().lower()
            if service in vault:
                entry = vault[service]
                print(f"\nService  : {entry['service']}")
                print(f"Username : {entry['username']}")
                print(f"Password : {entry['password']}\n")
            else:
                print("\n[!] Service not found.\n")

        elif choice == "5":
            service = input("Enter service name to delete: ").strip().lower()
            if service in vault:
                del vault[service]
                save_vault(vault, fernet)
                print(f"\n[+] Deleted {service}\n")
            else:
                print("\n[!] Service not found.\n")

        elif choice == "6":
            print("\nGoodbye! Stay secure.\n")
            break

        else:
            print("\nInvalid option.\n")

if __name__ == "__main__":
    main()
4. README.md
markdown
# PassForge

**Secure Password Generator & Local Password Manager**

A simple, offline, and encrypted password manager written in Python.  
Generate strong passwords and store them safely in an encrypted local vault.

## Features

- Strong password generator (custom length + symbols)
- Encrypted local vault (AES via Fernet + PBKDF2)
- Master password protection
- Add / View / Retrieve / Delete credentials
- Completely offline — no data leaves your computer

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/PassForge.git
cd PassForge
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
Usage
bash
python passforge.py
On first run you will create a Master Password.
Remember it — there is no recovery option (by design).

Security Notes
Vault is encrypted using cryptography library (Fernet)
Key is derived from your master password using PBKDF2-HMAC-SHA256 (480,000 iterations)
Never share your vault.json or salt.bin files
This is an educational project. For real-world use consider Bitwarden, 1Password, or KeePass
License
MIT


---

### How to put it on GitHub

1. Go to [github.com/new](https://github.com/new)
2. Repository name: **`PassForge`**
3. Description: `Secure Password Generator & Local Password Manager`
4. Public
5. **Do not** add README (we already have one)
6. Create repository
7. Then run these commands in your terminal:

```bash
mkdir PassForge
cd PassForge
# Create the 4 files above (copy-paste the code)

git init
git add .
git commit -m "Initial commit: PassForge - Password Generator & Manager"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/PassForge.git
git push -u origin main
Would you like me to also give you:

A web version (HTML + CSS + JS with localStorage)?
A version with a nicer GUI (using customtkinter)?
Or extra features (password strength meter, export, categories, etc.)?
Just tell me!




