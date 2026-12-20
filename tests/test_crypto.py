"""Unit tests untuk Crypto File Vault core engine."""

import hashlib
import os
import shutil
import sys
import tempfile

import pytest

# Pastikan src/ bisa diimpor saat menjalankan pytest dari root project.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from crypto_engine import encrypt_data, decrypt_data, DecryptionError
from file_manager import encrypt_file, decrypt_file, encrypt_folder, decrypt_folder


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _make_temp_dir() -> str:
    return tempfile.mkdtemp()


def _cleanup(path: str) -> None:
    shutil.rmtree(path, ignore_errors=True)


def test_encrypt_decrypt_binary_file():
    tmp = _make_temp_dir()
    try:
        src = os.path.join(tmp, "test.docx")
        data = os.urandom(1024 * 64)  # simulasi biner .docx / ZIP
        with open(src, "wb") as f:
            f.write(data)

        enc = os.path.join(tmp, "test.docx.enc")
        dec = os.path.join(tmp, "test_decrypted.docx")

        encrypt_file(src, enc, "strong-pass")
        decrypt_file(enc, dec, "strong-pass")

        assert _sha256(src) == _sha256(dec)
    finally:
        _cleanup(tmp)


def test_wrong_password_raises_decryption_error():
    tmp = _make_temp_dir()
    try:
        src = os.path.join(tmp, "data.bin")
        with open(src, "wb") as f:
            f.write(b"sensitive content")

        enc = os.path.join(tmp, "data.bin.enc")
        encrypt_file(src, enc, "correct-password")

        dec = os.path.join(tmp, "data.decrypted")
        with pytest.raises(DecryptionError):
            decrypt_file(enc, dec, "wrong-password")
        # File output tak boleh tersisa rusak.
        assert not os.path.exists(dec) or os.path.getsize(dec) == 0
    finally:
        _cleanup(tmp)


def test_modified_encrypted_file_raises():
    tmp = _make_temp_dir()
    try:
        src = os.path.join(tmp, "data.bin")
        with open(src, "wb") as f:
            f.write(b"original content")

        enc = os.path.join(tmp, "data.bin.enc")
        encrypt_file(src, enc, "password")

        # Koruskan ciphertext di akhir file.
        with open(enc, "r+b") as f:
            f.seek(-1, 2)
            f.write(b"\x00")

        dec = os.path.join(tmp, "data.decrypted")
        with pytest.raises(DecryptionError):
            decrypt_file(enc, dec, "password")
    finally:
        _cleanup(tmp)


def test_nested_folder_roundtrip():
    tmp = _make_temp_dir()
    try:
        sub = os.path.join(tmp, "sub", "deep")
        os.makedirs(sub)

        originals = {
            os.path.join(tmp, "a.txt"): b"hello world",
            os.path.join(sub, "b.bin"): os.urandom(256),
            os.path.join(tmp, "c.docx"): b"fake docx zip content",
        }
        for path, content in originals.items():
            with open(path, "wb") as f:
                f.write(content)

        encrypt_folder(tmp, "folder-pass")
        decrypt_folder(tmp, "folder-pass")

        for path, content in originals.items():
            with open(path, "rb") as f:
                assert f.read() == content
    finally:
        _cleanup(tmp)


def test_encrypt_folder_skips_existing_enc():
    tmp = _make_temp_dir()
    try:
        fake_enc = os.path.join(tmp, "already.enc")
        with open(fake_enc, "wb") as f:
            f.write(b"fake encrypted data")

        real_file = os.path.join(tmp, "real.txt")
        with open(real_file, "wb") as f:
            f.write(b"real content")

        encrypt_folder(tmp, "pass")

        # File .enc yang sudah ada tidak boleh di-enkripsi ulang.
        with open(fake_enc, "rb") as f:
            assert f.read() == b"fake encrypted data"
        # File asli harus sudah mendapatkan pasangan .enc.
        assert os.path.exists(real_file + ".enc")
    finally:
        _cleanup(tmp)
