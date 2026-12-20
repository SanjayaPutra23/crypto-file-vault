"""Desktop GUI untuk Crypto File Vault menggunakan customtkinter."""

import os
import threading

import customtkinter as ctk
from tkinter import filedialog, messagebox

from crypto_engine import DecryptionError
from file_manager import encrypt_file, decrypt_file, encrypt_folder, decrypt_folder


class CryptoFileVaultApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Crypto File Vault")
        self.geometry("720x560")
        self.resizable(True, True)
        ctk.set_appearance_mode("dark")
        ctk.set_color_scheme("blue")

        self.selected_path = None
        self.mode = "file"
        self.is_processing = False

        self._build_ui()

    def _build_ui(self):
        # Header
        header = ctk.CTkLabel(
            self, text="Crypto File Vault", font=("Helvetica", 24, "bold")
        )
        header.pack(pady=10)

        # Mode selector
        mode_frame = ctk.CTkFrame(self)
        mode_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(mode_frame, text="Mode:", font=("Helvetica", 12)).pack(
            side="left", padx=5
        )
        self.mode_var = ctk.StringVar(value="file")
        ctk.CTkRadioButton(
            mode_frame, text="File Tunggal", variable=self.mode_var,
            value="file", command=self._on_mode_change,
        ).pack(side="left", padx=5)
        ctk.CTkRadioButton(
            mode_frame, text="Folder", variable=self.mode_var,
            value="folder", command=self._on_mode_change,
        ).pack(side="left", padx=5)

        # Path selector
        path_frame = ctk.CTkFrame(self)
        path_frame.pack(pady=10, padx=20, fill="x")

        self.select_btn = ctk.CTkButton(
            path_frame, text="Pilih File", command=self._select_path, width=120
        )
        self.select_btn.pack(side="left", padx=5)

        self.path_label = ctk.CTkLabel(
            path_frame, text="Belum ada yang dipilih",
            text_color="gray", font=("Helvetica", 10),
        )
        self.path_label.pack(side="left", padx=10, fill="x", expand=True)

        # Password frame
        pwd_frame = ctk.CTkFrame(self)
        pwd_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(pwd_frame, text="Password:", font=("Helvetica", 11)).pack(
            side="left", padx=5
        )

        self.pwd_entry = ctk.CTkEntry(
            pwd_frame, show="*", font=("Helvetica", 11), width=200
        )
        self.pwd_entry.pack(side="left", padx=5)

        self.show_pwd_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            pwd_frame, text="Tampilkan", variable=self.show_pwd_var,
            command=self._toggle_password, font=("Helvetica", 10),
        ).pack(side="left", padx=5)

        # Delete original checkbox
        self.delete_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            self, text="Hapus file asli setelah berhasil",
            variable=self.delete_var, font=("Helvetica", 10),
        ).pack(pady=5, padx=20, anchor="w")

        # Action buttons
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=15, padx=20, fill="x")

        self.encrypt_btn = ctk.CTkButton(
            btn_frame, text="Enkripsi", command=self._encrypt, width=150
        )
        self.encrypt_btn.pack(side="left", padx=5)

        self.decrypt_btn = ctk.CTkButton(
            btn_frame, text="Dekripsi", command=self._decrypt, width=150
        )
        self.decrypt_btn.pack(side="left", padx=5)

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(self, mode="indeterminate")
        self.progress_bar.pack(pady=5, padx=20, fill="x")
        self.progress_bar.set(0)

        # Status label
        self.status_label = ctk.CTkLabel(
            self, text="Siap", text_color="gray", font=("Helvetica", 10)
        )
        self.status_label.pack(pady=2, padx=20, anchor="w")

        # Log area
        log_label = ctk.CTkLabel(self, text="Log Aktivitas:", font=("Helvetica", 10))
        log_label.pack(pady=(10, 2), padx=20, anchor="w")

        self.log_text = ctk.CTkTextbox(self, height=120, font=("Helvetica", 9))
        self.log_text.pack(pady=5, padx=20, fill="both", expand=True)
        self.log_text.configure(state="disabled")
    def _on_mode_change(self):
        self.mode = self.mode_var.get()
        self.selected_path = None
        self.path_label.configure(text="Belum ada yang dipilih", text_color="gray")
        btn_text = "Pilih Folder" if self.mode == "folder" else "Pilih File"
        self.select_btn.configure(text=btn_text)
        self._log(f"Mode diubah ke: {self.mode}")

    def _select_path(self):
        if self.mode == "folder":
            path = filedialog.askdirectory(title="Pilih Folder")
        else:
            path = filedialog.askopenfilename(title="Pilih File")
        if path:
            self.selected_path = path
            display_path = os.path.basename(path) or path
            self.path_label.configure(text=display_path, text_color="white")
            self._log(f"Path dipilih: {display_path}")

    def _toggle_password(self):
        if self.show_pwd_var.get():
            self.pwd_entry.configure(show="")
        else:
            self.pwd_entry.configure(show="*")

    def _log(self, message: str):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _update_status(self, message: str, current: int = 0, total: int = 0):
        if total > 0:
            self.status_label.configure(text=f"{message} ({current}/{total})")
        else:
            self.status_label.configure(text=message)
        self.update_idletasks()

    def _progress_callback(self, current: int, total: int, filename: str):
        self._update_status(f"Memproses: {filename}", current, total)

    def _encrypt(self):
        if not self._validate_inputs():
            return
        if self.is_processing:
            messagebox.showwarning("Warning", "Proses sedang berlangsung.")
            return
        self.is_processing = True
        self.encrypt_btn.configure(state="disabled")
        self.decrypt_btn.configure(state="disabled")
        self.progress_bar.start()

        def task():
            try:
                pwd = self.pwd_entry.get()
                delete_orig = self.delete_var.get()
                self._update_status("Memulai enkripsi...")
                self._log("--- Enkripsi dimulai ---")

                if self.mode == "file":
                    output_path = self.selected_path + ".enc"
                    encrypt_file(
                        self.selected_path,
                        output_path,
                        pwd,
                        delete_original=delete_orig,
                        progress_callback=self._progress_callback,
                    )
                    self._log(f"File terenkripsi: {os.path.basename(output_path)}")
                else:
                    encrypt_folder(
                        self.selected_path,
                        pwd,
                        delete_original=delete_orig,
                        progress_callback=self._progress_callback,
                    )
                    self._log(f"Folder terenkripsi: {os.path.basename(self.selected_path)}")

                self._update_status("Enkripsi selesai")
                self._log("✓ Enkripsi berhasil")
                messagebox.showinfo("Sukses", "Enkripsi selesai.")
            except Exception as e:
                self._log(f"✗ Error enkripsi: {str(e)}")
                messagebox.showerror("Error", f"Enkripsi gagal: {str(e)}")
                self._update_status("Error")
            finally:
                self.is_processing = False
                self.encrypt_btn.configure(state="normal")
                self.decrypt_btn.configure(state="normal")
                self.progress_bar.stop()
                self.progress_bar.set(0)

        thread = threading.Thread(target=task, daemon=True)
        thread.start()

    def _decrypt(self):
        if not self._validate_inputs():
            return
        if self.is_processing:
            messagebox.showwarning("Warning", "Proses sedang berlangsung.")
            return

        if self.mode == "file" and not self.selected_path.endswith(".enc"):
            messagebox.showerror(
                "Error", "File harus berakhiran .enc untuk didekripsi."
            )
            self._log("Error: File bukan format .enc valid")
            return

        self.is_processing = True
        self.encrypt_btn.configure(state="disabled")
        self.decrypt_btn.configure(state="disabled")
        self.progress_bar.start()

        def task():
            try:
                pwd = self.pwd_entry.get()
                delete_orig = self.delete_var.get()
                self._update_status("Memulai dekripsi...")
                self._log("--- Dekripsi dimulai ---")

                if self.mode == "file":
                    output_path = self.selected_path[:-4]
                    decrypt_file(
                        self.selected_path,
                        output_path,
                        pwd,
                        delete_original=delete_orig,
                        progress_callback=self._progress_callback,
                    )
                    self._log(f"File terdekripsi: {os.path.basename(output_path)}")
                else:
                    decrypt_folder(
                        self.selected_path,
                        pwd,
                        delete_original=delete_orig,
                        progress_callback=self._progress_callback,
                    )
                    self._log(f"Folder terdekripsi: {os.path.basename(self.selected_path)}")

                self._update_status("Dekripsi selesai")
                self._log("✓ Dekripsi berhasil")
                messagebox.showinfo("Sukses", "Dekripsi selesai.")
            except DecryptionError as e:
                self._log("✗ Error dekripsi: Password salah atau file korup")
                messagebox.showerror(
                    "Error Dekripsi",
                    "Password salah atau file terkorupsi. Dekripsi dibatalkan.",
                )
                self._update_status("Error dekripsi")
            except Exception as e:
                self._log(f"✗ Error dekripsi: {str(e)}")
                messagebox.showerror("Error", f"Dekripsi gagal: {str(e)}")
                self._update_status("Error")
            finally:
                self.is_processing = False
                self.encrypt_btn.configure(state="normal")
                self.decrypt_btn.configure(state="normal")
                self.progress_bar.stop()
                self.progress_bar.set(0)

        thread = threading.Thread(target=task, daemon=True)
        thread.start()


def main():
    app = CryptoFileVaultApp()
    app.mainloop()


if __name__ == "__main__":
    main()
