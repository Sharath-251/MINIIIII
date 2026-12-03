import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

NONCE_SIZE = 12


def get_master_key() -> bytes:
    """Derive a 32-byte master key from MASTER_KEY env var."""
    raw = os.getenv("MASTER_KEY", "")
    if not raw:
        raise RuntimeError("MASTER_KEY is not set in environment.")
    try:
        decoded = base64.urlsafe_b64decode(raw.encode("utf-8"))
        if len(decoded) == 32:
            return decoded
    except Exception:
        pass
    return hashlib.sha256(raw.encode("utf-8")).digest()


def generate_user_dek() -> bytes:
    """Generate a random 256-bit per-user Data Encryption Key."""
    return os.urandom(32)


def wrap_dek(dek: bytes) -> bytes:
    """Encrypt (wrap) a user DEK using the master key."""
    return encrypt_bytes(get_master_key(), dek)


def unwrap_dek(wrapped_dek: bytes) -> bytes:
    """Decrypt (unwrap) a user DEK using the master key."""
    return decrypt_bytes(get_master_key(), wrapped_dek)


def encrypt_bytes(key: bytes, plaintext: bytes) -> bytes:
    """Encrypt bytes using AES-256-GCM (nonce prepended)."""
    nonce = os.urandom(NONCE_SIZE)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)
    return nonce + ciphertext


def decrypt_bytes(key: bytes, blob: bytes) -> bytes:
    """Decrypt AES-256-GCM bytes (expects 12-byte nonce prefix)."""
    if len(blob) <= NONCE_SIZE:
        raise ValueError("Invalid encrypted payload.")
    nonce = blob[:NONCE_SIZE]
    ciphertext = blob[NONCE_SIZE:]
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext, None)
