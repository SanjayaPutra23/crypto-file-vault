"""Core cryptography engine for Crypto File Vault."""

import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag

MAGIC_HEADER = b"CFV1"
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
ITERATIONS = 200_000


class DecryptionError(Exception):
    """Dilempar saat dekripsi gagal (password salah atau file korup)."""


def derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_data(password: str, data: bytes) -> bytes:
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    key = derive_key(password, salt)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, data, None)
    return MAGIC_HEADER + salt + nonce + ciphertext


def decrypt_data(password: str, data: bytes) -> bytes:
    if len(data) < len(MAGIC_HEADER) + SALT_SIZE + NONCE_SIZE:
        raise DecryptionError("File terlalu pendek, bukan file CFV1 valid.")
    if data[:len(MAGIC_HEADER)] != MAGIC_HEADER:
        raise DecryptionError("Header tidak valid, bukan file Crypto File Vault.")
    salt = data[len(MAGIC_HEADER):len(MAGIC_HEADER) + SALT_SIZE]
    nonce = data[len(MAGIC_HEADER) + SALT_SIZE:len(MAGIC_HEADER) + SALT_SIZE + NONCE_SIZE]
    ciphertext = data[len(MAGIC_HEADER) + SALT_SIZE + NONCE_SIZE:]
    key = derive_key(password, salt)
    aesgcm = AESGCM(key)
    try:
        return aesgcm.decrypt(nonce, ciphertext, None)
    except InvalidTag as exc:
        raise DecryptionError("Password salah atau file korup (GCM tag tidak valid).") from exc
