import os
import pytest
from cryptography.exceptions import InvalidTag

from app.services.encryption import (
    decrypt_bytes,
    encrypt_bytes,
    generate_user_dek,
    unwrap_dek,
    wrap_dek,
)


def test_encrypt_decrypt_roundtrip():
    key = generate_user_dek()
    secret = b"Hemoglobin 13.5 g/dL"
    blob = encrypt_bytes(key, secret)
    assert blob != secret
    assert decrypt_bytes(key, blob) == secret


def test_wrong_key_fails():
    key1 = generate_user_dek()
    key2 = generate_user_dek()
    blob = encrypt_bytes(key1, b"sensitive report")
    with pytest.raises(InvalidTag):
        decrypt_bytes(key2, blob)


def test_dek_wrapping_roundtrip(monkeypatch):
    monkeypatch.setenv("MASTER_KEY", "test-master-key-for-unit-tests")
    dek = generate_user_dek()
    wrapped = wrap_dek(dek)
    assert wrapped != dek
    assert unwrap_dek(wrapped) == dek
