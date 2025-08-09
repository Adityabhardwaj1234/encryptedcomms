# generate_keys.py
import os, json, base64, hashlib
from cryptography.fernet import Fernet
from shared_config import PASSPHRASE

# --- 1. Generate AES-256 key ---
aes_key = os.urandom(32)  # 32 bytes = 256-bit

# --- 2. Encrypt AES key with Fernet (derived from passphrase) ---
derived_key = base64.urlsafe_b64encode(hashlib.sha256(PASSPHRASE).digest())
f = Fernet(derived_key)
encrypted_aes_key = base64.b64encode(f.encrypt(aes_key)).decode()

# --- 3. Create API key and hash it ---
api_key_plain = base64.urlsafe_b64encode(os.urandom(16)).decode()  # Give to JS
api_key_hash = hashlib.sha256(api_key_plain.encode()).hexdigest()

# --- 4. Save to config.json ---
config = {
    "api_key": api_key_hash,
    "encrypted_aes_key": encrypted_aes_key
}

with open("config.json", "w") as f:
    json.dump(config, f, indent=4)

print("✅ Config generated!")
print(f"Your API key (give to JS): {api_key_plain}")
