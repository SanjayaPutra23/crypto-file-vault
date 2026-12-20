@echo off
REM Crypto File Vault - Launcher Script untuk Windows

REM Cek apakah virtual environment sudah ada
if not exist "venv" (
    echo Membuat virtual environment...
    python -m venv venv
)

REM Aktifkan virtual environment
call venv\Scripts\activate.bat

REM Install dependencies jika belum ada
echo Memastikan dependencies terinstall...
pip install -q -r requirements.txt

REM Jalankan aplikasi
echo Memulai Crypto File Vault...
python main.py

REM Jika aplikasi ditutup, deaktifkan venv
deactivate
