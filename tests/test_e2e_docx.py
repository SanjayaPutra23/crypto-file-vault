"""End-to-end tests untuk Crypto File Vault dengan edge cases."""

import hashlib
import os
import shutil
import sys
import tempfile
import zipfile

import pytest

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


def _make_valid_docx(path: str) -> None:
    """Buat file DOCX valid (ZIP dengan struktur Word minimal)."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", b"<?xml version='1.0'?><Types/>")
        z.writestr("word/document.xml", b"<?xml version='1.0'?><document/>")
        z.writestr("_rels/.rels", b"<?xml version='1.0'?><Relationships/>")


class TestE2EDocx:
    """Test enkripsi/dekripsi DOCX nyata."""

    def test_valid_docx_encrypt_decrypt(self):
        tmp = _make_temp_dir()
        try:
            docx_path = os.path.join(tmp, "test.docx")
            _make_valid_docx(docx_path)

            with open(docx_path, "rb") as f:
                assert f.read(4) == b"PK\x03\x04"

            enc_path = os.path.join(tmp, "test.docx.enc")
            decrypt_path = os.path.join(tmp, "test_decrypted.docx")

            encrypt_file(docx_path, enc_path, "docx-password")

            with open(enc_path, "rb") as f:
                assert f.read(4) != b"PK\x03\x04"

            decrypt_file(enc_path, decrypt_path, "docx-password")

            assert _sha256(docx_path) == _sha256(decrypt_path)

            with zipfile.ZipFile(decrypt_path, "r") as z:
                assert "[Content_Types].xml" in z.namelist()
        finally:
            _cleanup(tmp)


class TestEdgeCases:
    """Test edge cases dan skenario khusus."""

    def test_filename_with_spaces_and_special_chars(self):
        tmp = _make_temp_dir()
        try:
            fname = os.path.join(tmp, "my file (v2) [final].txt")
            with open(fname, "wb") as f:
                f.write(b"content with special chars in name")

            enc_path = fname + ".enc"
            dec_path = os.path.join(tmp, "my file (v2) [final] decrypted.txt")

            encrypt_file(fname, enc_path, "pass123")
            decrypt_file(enc_path, dec_path, "pass123")

            with open(dec_path, "rb") as f:
                assert f.read() == b"content with special chars in name"
        finally:
            _cleanup(tmp)

    def test_folder_with_mixed_enc_and_regular_files(self):
        tmp = _make_temp_dir()
        try:
            regular = os.path.join(tmp, "data.txt")
            with open(regular, "wb") as f:
                f.write(b"regular file")

            existing_enc = os.path.join(tmp, "existing.bin.enc")
            with open(existing_enc, "wb") as f:
                f.write(b"fake encrypted data")

            encrypt_folder(tmp, "folder-pass")

            assert os.path.exists(regular + ".enc")

            with open(existing_enc, "rb") as f:
                assert f.read() == b"fake encrypted data"
        finally:
            _cleanup(tmp)

    def test_empty_folder(self):
        tmp = _make_temp_dir()
        try:
            empty_folder = os.path.join(tmp, "empty")
            os.makedirs(empty_folder)

            decrypt_folder(empty_folder, "password")
        finally:
            _cleanup(tmp)

    def test_output_file_exists_conflict(self):
        tmp = _make_temp_dir()
        try:
            src = os.path.join(tmp, "data.txt")
            with open(src, "wb") as f:
                f.write(b"original")

            enc_path = os.path.join(tmp, "data.txt.enc")
            output_exists = os.path.join(tmp, "output.txt")

            with open(output_exists, "wb") as f:
                f.write(b"existing output")

            encrypt_file(src, enc_path, "pass")

            decrypt_file(enc_path, output_exists, "pass")

            with open(output_exists, "rb") as f:
                assert f.read() == b"original"
        finally:
            _cleanup(tmp)

    def test_decrypt_with_wrong_password_no_output_file(self):
        tmp = _make_temp_dir()
        try:
            src = os.path.join(tmp, "data.txt")
            with open(src, "wb") as f:
                f.write(b"secret data")

            enc_path = os.path.join(tmp, "data.txt.enc")
            dec_path = os.path.join(tmp, "decrypted.txt")

            encrypt_file(src, enc_path, "correct-pass")

            with pytest.raises(DecryptionError):
                decrypt_file(enc_path, dec_path, "wrong-pass")

            if os.path.exists(dec_path):
                assert os.path.getsize(dec_path) == 0
        finally:
            _cleanup(tmp)

    def test_large_file_encryption(self):
        tmp = _make_temp_dir()
        try:
            large_file = os.path.join(tmp, "large.bin")
            large_data = os.urandom(10 * 1024 * 1024)
            with open(large_file, "wb") as f:
                f.write(large_data)

            enc_path = os.path.join(tmp, "large.bin.enc")
            dec_path = os.path.join(tmp, "large_decrypted.bin")

            encrypt_file(large_file, enc_path, "pass")
            decrypt_file(enc_path, dec_path, "pass")

            assert _sha256(large_file) == _sha256(dec_path)
        finally:
            _cleanup(tmp)


class TestSecurityAudit:
    """Audit keamanan: pastikan password tidak ter-expose."""

    def test_password_not_in_error_message(self):
        tmp = _make_temp_dir()
        try:
            src = os.path.join(tmp, "data.txt")
            with open(src, "wb") as f:
                f.write(b"data")

            enc_path = os.path.join(tmp, "data.txt.enc")
            secret_password = "super-secret-pwd-12345"

            encrypt_file(src, enc_path, secret_password)

            with open(enc_path, "r+b") as f:
                f.seek(-1, 2)
                f.write(b"\x00")

            dec_path = os.path.join(tmp, "decrypted.txt")
            try:
                decrypt_file(enc_path, dec_path, "wrong-password")
            except DecryptionError as e:
                assert secret_password not in str(e)
                assert "wrong-password" not in str(e)
        finally:
            _cleanup(tmp)

    def test_crypto_data_decrypt_error_safe(self):
        """Test bahwa decrypt_data tidak expose password dalam exception."""
        enc_data = b"CFV1" + b"\x00" * 16 + b"\x00" * 12 + b"corrupted"
        try:
            decrypt_data("my-secret-password", enc_data)
        except DecryptionError as e:
            assert "my-secret-password" not in str(e)
