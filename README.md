
# PassForge 🔒︎⚷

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
git clone https://github.com/pragyaonherlaptop/PassForge.git
cd PassForge
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
