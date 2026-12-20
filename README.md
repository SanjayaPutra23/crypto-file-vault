# Crypto File Vault

Aplikasi desktop keamanan dan enkripsi file/folder berbasis Python dengan antarmuka grafis modern (`customtkinter`) dan pustaka kriptografi standar industri (`cryptography`). Proyek ini dikembangkan untuk memenuhi tugas mata kuliah Kriptografi dan Keamanan Informasi.

---

## 🛠️ Arsitektur Kriptografi & Keamanan

Crypto File Vault menerapkan standar kriptografi authenticated encryption dengan spesifikasi tinggi:

1. **Enkripsi Simetris:** **AES-256-GCM** (Advanced Encryption Standard dalam Galois/Counter Mode). Menyediakan kerahasiaan sekaligus integritas dan autentikasi data (Authenticated Encryption with Associated Data - AEAD).
2. **Key Derivation Function (KDF):** **PBKDF2-HMAC-SHA256** dengan minimal **200.000 iterasi** untuk memperlambat serangan *brute-force* dan *dictionary attack* pada *password* pengguna.
3. **Randomness:**
   - **Salt:** Acak sepanjang **16 byte** (`os.urandom(16)`) yang unik untuk setiap proses enkripsi guna mencegah *rainbow table attack*.
   - **Nonce / IV:** Acak sepanjang **12 byte** (`os.urandom(12)`) yang unik di setiap operasi enkripsi untuk menjamin keamanan mode GCM.
4. **Struktur Biner File `.enc`:**
   ```
   [MAGIC_HEADER 4 byte: b"CFV1"] + [SALT 16 byte] + [NONCE 12 byte] + [CIPHERTEXT + GCM TAG]
   ```
   - **Magic Header:** Berfungsi sebagai validator cepat untuk mengenali file `.enc` yang sah.
   - **GCM Tag (16 byte terakhir dari ciphertext):** Digunakan untuk mendeteksi perubahan atau korupsi pada file serta memverifikasi kebenaran *password* saat dekripsi.

---

## ❓ FAQ Kriptografi

### 1. Mengapa Dokumen Word Terlihat "Rusak" Saat Dieneskripsi?
Saat file `.docx` dienkripsi, seluruh byte dokumen (termasuk header ZIP `PK\x03\x04` yang menandai struktur arsip Word) diacak sepenuhnya oleh cipher AES-256-GCM menjadi *ciphertext* acak. Microsoft Word tidak lagi mengenali struktur file tersebut karena magic header aslinya tertutup oleh format `.enc` CFV1. Setelah didekripsi kembali dengan password yang benar, struktur byte dikembalikan 100% utuh dan dokumen dapat dibuka normal di Microsoft Word.

### 2. Perbedaan `bcrypt` vs Enkripsi Simetris (AES-256-GCM)
- **`bcrypt` (Hashing Satu Arah):** Dirancang khusus untuk menyimpan *password* (otentikasi). Bersifat *one-way hash* (tidak bisa didekripsi kembali untuk mendapatkan teks asli). Digunakan untuk mencocokkan password login.
- **Enkripsi Simetris (AES-256-GCM):** Dirancang untuk mengamankan data/file (dua arah). Data dienkripsi menjadi *ciphertext* dengan kunci tertentu dan **dapat didekripsi kembali** menjadi file asli menggunakan kunci/password yang sama.

---

## ✨ Fitur Utama

- **Enkripsi & Dekripsi File Tunggal:** Mendukung semua jenis file (dokumen, gambar, arsip, biner).
- **Enkripsi & Dekripsi Folder Rekursif:** Memproses seluruh file di dalam folder dan subfolder secara otomatis.
- **Pencegahan Enkripsi Ganda:** Melewati file yang sudah berakhiran `.enc` saat enkripsi folder.
- **Progress & Threading:** Proses berjalan di background thread dengan progress bar interaktif sehingga GUI tidak *freeze*.
- **Anti-Korupsi Data:** Validasi header dan GCM tag ketat; jika dekripsi gagal (password salah/file korup), file output tidak akan dibuat atau dibiarkan kosong (tidak meninggalkan file rusak).
- **Opsi Hapus File Asli:** Checkbox opsional untuk menghapus file sumber setelah berhasil dienkripsi/didekripsi.

---

## 🚀 Panduan Instalasi & Menjalankan

### Prasyarat
- Python 3.10+ terinstal.

### 1. Clone & Setup Virtual Environment
```bash
git clone https://github.com/SanjayaPutra23/crypto-file-vault.git
cd crypto-file-vault
python -m venv venv
```
Aktifkan virtual environment:
- **Windows (Command Prompt):**
  ```cmd
  venv\Scripts\activate.bat
  ```
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```

### 2. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Menjalankan Aplikasi GUI

#### Opsi A: Menggunakan `run.bat` (Cara Tercepat - Windows)
Cukup **klik dua kali** file `run.bat` di folder project. Script ini akan otomatis:
- Membuat virtual environment (jika belum ada).
- Mengaktifkan virtual environment.
- Menginstall dependencies dari `requirements.txt`.
- Menjalankan aplikasi GUI.

#### Opsi B: Menjalankan Manual
```bash
python main.py
```
(Pastikan virtual environment sudah aktif dan dependencies sudah terinstall)

### 4. Menjalankan Unit & E2E Tests (`pytest`)
```bash
python -m pytest tests/ -v
```

---

## 📁 Struktur Project
```
crypto-file-vault/
├── src/
│   ├── __init__.py
│   ├── crypto_engine.py    # Core AES-256-GCM & PBKDF2
│   └── file_manager.py     # File/folder recursive manager
├── tests/
│   ├── test_crypto.py      # Unit tests
│   └── test_e2e_docx.py    # E2E & edge cases tests
├── main.py                 # GUI entry point
├── requirements.txt        # Dependencies
├── .gitignore
├── README.md               # Dokumentasi utama
└── DEMO_GUIDE.md           # Panduan demo presentasi
