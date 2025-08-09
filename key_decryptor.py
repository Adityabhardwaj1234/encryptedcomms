# key_decryptor.py
from cryptography.fernet import Fernet
import base64, hashlib
from shared_config import PASSPHRASE

def decrypt_key(encrypted_key_b64):
    """
    Decrypts the AES key from config.json using the shared passphrase.
    """
    # Derive Fernet key from passphrase (SHA256 -> base64)
    derived_key = base64.urlsafe_b64encode(hashlib.sha256(PASSPHRASE).digest())
    f = Fernet(derived_key)
    return f.decrypt(base64.b64decode(encrypted_key_b64))
