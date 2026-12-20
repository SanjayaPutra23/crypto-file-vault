# Panduan Skenario Demo (Presentasi 3–5 Menit)

Panduan praktis ini dirancang untuk mendemonstrasikan aplikasi **Crypto File Vault** di depan dosen dan rekan kuliah dengan lancar dan meyakinkan.

---

## ⏱️ Timeline Demo (Total: ~4 Menit)

### 1. Pengenalan Singkat (0:00 - 0:45)
- **Pernyataan pembuka:** "Selamat pagi/siang Pak/Ibu Dosen, hari ini kami akan mendemonstrasikan Crypto File Vault, aplikasi pengamanan file dan folder berbasis AES-256-GCM dan PBKDF2."
- **Tampilkan GUI:** Jalankan `python main.py` dan tunjukkan antarmuka dark mode `customtkinter` yang bersih dan responsif.

### 2. Demo Enkripsi File Word & Pembuktian Rusak (0:45 - 2:00)
- **Langkah 1:** Siapkan file contoh laporan `.docx` (atau buat file Word dummy).
- **Langkah 2:** Klik **"Pilih File"**, arahkan ke file `.docx` tersebut.
- **Langkah 3:** Masukkan password rahasia (contoh: `kripto2026`).
- **Langkah 4:** Klik tombol **"Enkripsi"**. Tunjukkan progress bar dan log aktivitas real-time.
- **Langkah 5 (Bukti Keamanan):** Coba buka file `.docx.enc` yang baru dihasilkan menggunakan Microsoft Word. Word akan menampilkan pesan error (*"The file cannot be opened because there are problems with the contents"* atau sejenisnya) karena header ZIP telah dienkripsi oleh AES-GCM.

### 3. Demo Uji Password Salah & Integritas File (2:00 - 3:00)
- **Langkah 1:** Pilih file `.docx.enc` yang telah dienkripsi tadi.
- **Langkah 2:** Masukkan **password yang salah** (contoh: `salah123`).
- **Langkah 3:** Klik **"Dekripsi"**.
- **Langkah 4 (Bukti Validasi):** Aplikasi akan menolak dekripsi dan memunculkan pesan error ramah: *"Password salah atau file terkorupsi"*. Pastikan ditekankan bahwa GCM tag berhasil mencegah dekripsi dengan kunci yang salah tanpa merusak sistem.
- **Langkah 5:** Masukkan password yang benar (`kripto2026`), lalu klik **"Dekripsi"**. File kembali utuh dan dapat dibuka normal di Microsoft Word.

### 4. Demo Enkripsi Folder Rekursif (3:00 - 4:00)
- **Langkah 1:** Beralih ke mode **"Folder"** menggunakan radio button.
- **Langkah 2:** Pilih folder contoh yang berisi beberapa file (misal: dokumen, gambar, subfolder).
- **Langkah 3:** Klik **"Enkripsi"**. Perhatikan progress bar menampilkan proses satu per satu secara rekursif.
- **Langkah 4:** Tunjukkan bahwa file `.enc` terbentuk di setiap subfolder dan file `.enc` yang sudah ada dilewati secara otomatis.

### 5. Penutup & Tanya Jawab (4:00 - 4:30)
- Sebutkan bahwa seluruh modul telah diuji melalui automated unit & e2e tests (`pytest`).
- Buka sesi tanya jawab.

---

## 💡 Tips Penting Saat Presentasi
- Pastikan virtual environment sudah aktif sebelum presentasi dimulai.
- Siapkan file sampel di satu folder khusus agar mudah diakses saat demo.
- Gunakan tombol **"Tampilkan"** pada password jika ingin memperlihatkan kepada penguji bahwa input password dapat diverifikasi.
