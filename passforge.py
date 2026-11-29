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
