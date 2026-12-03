import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

NONCE_SIZE = 12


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
