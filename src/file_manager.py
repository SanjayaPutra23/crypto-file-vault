"""Manajer enkripsi/dekripsi file dan folder untuk Crypto File Vault."""

import os
from typing import Callable, Optional

from crypto_engine import encrypt_data, decrypt_data, DecryptionError


def _iter_files(folder: str):
    for root, _dirs, files in os.walk(folder):
        for name in files:
            yield os.path.join(root, name)


def encrypt_file(input_path: str, output_path: str, password: str,
                 delete_original: bool = False,
                 progress_callback: Optional[Callable[[int, int, str], None]] = None) -> None:
    with open(input_path, "rb") as f:
        data = f.read()
    encrypted = encrypt_data(password, data)
    with open(output_path, "wb") as f:
        f.write(encrypted)
    if progress_callback:
        progress_callback(1, 1, os.path.basename(input_path))
    if delete_original:
        os.remove(input_path)


def decrypt_file(input_path: str, output_path: str, password: str,
                 delete_original: bool = False,
                 progress_callback: Optional[Callable[[int, int, str], None]] = None) -> None:
    with open(input_path, "rb") as f:
        data = f.read()
    # Dekripsi dulu, baru tulis output. Jika gagal, file output tak pernah dibuat/rusak.
    decrypted = decrypt_data(password, data)
    with open(output_path, "wb") as f:
        f.write(decrypted)
    if progress_callback:
        progress_callback(1, 1, os.path.basename(input_path))
    if delete_original:
        os.remove(input_path)


def encrypt_folder(folder_path: str, password: str,
                   delete_original: bool = False,
                   progress_callback: Optional[Callable[[int, int, str], None]] = None) -> None:
    files = [f for f in _iter_files(folder_path) if not f.endswith(".enc")]
    total = len(files)
    for current, file_path in enumerate(files, start=1):
        enc_path = file_path + ".enc"
        encrypt_file(file_path, enc_path, password, delete_original=delete_original)
        if progress_callback:
            progress_callback(current, total, os.path.basename(file_path))


def decrypt_folder(folder_path: str, password: str,
                   delete_original: bool = False,
                   progress_callback: Optional[Callable[[int, int, str], None]] = None) -> None:
    files = [f for f in _iter_files(folder_path) if f.endswith(".enc")]
    total = len(files)
    for current, file_path in enumerate(files, start=1):
        out_path = file_path[:-4] if file_path.endswith(".enc") else file_path
        decrypt_file(file_path, out_path, password, delete_original=delete_original)
        if progress_callback:
            progress_callback(current, total, os.path.basename(file_path))
