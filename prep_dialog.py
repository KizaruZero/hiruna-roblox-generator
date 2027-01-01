"""User-triggered, local registration preparation dialog."""
import tkinter as tk
from tkinter import ttk, messagebox

from registration_prep import suggest_username, suggest_password


class RegistrationPrepDialog(tk.Toplevel):
    def __init__(self, parent, open_official):
        super().__init__(parent)
        self.title("Hiruna | Persiapan registrasi")
        self.transient(parent)
        self.resizable(True, False)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.open_official = open_official
        self.username = tk.StringVar(self, value=suggest_username())
        self.password = tk.StringVar(self, value=suggest_password())
        self.reveal = tk.BooleanVar(self, value=False)
        self.frame = ttk.Frame(self, padding=20)
        self.frame.pack(fill="both", expand=True)
        self.frame.columnconfigure(0, weight=1)
        ttk.Label(self.frame, text="Persiapan satu akun", font=("Segoe UI", 15, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(self.frame, text="Saran lokal; bukan pemeriksaan ketersediaan username Roblox.", wraplength=450).grid(row=1, column=0, columnspan=2, sticky="w", pady=(3, 12))
        ttk.Label(self.frame, text="Username").grid(row=2, column=0, sticky="w")
        ttk.Entry(self.frame, textvariable=self.username, width=40).grid(row=3, column=0, sticky="ew")
        ttk.Button(self.frame, text="Salin", command=self.copy_username).grid(row=3, column=1, padx=(8, 0))
        ttk.Label(self.frame, text="Password (dapat diedit untuk sesi ini)").grid(row=4, column=0, sticky="w", pady=(12,0))
        self.password_entry = ttk.Entry(self.frame, show="•", textvariable=self.password, width=40)
        self.password_entry.grid(row=5, column=0, sticky="ew")
        ttk.Button(self.frame, text="Salin", command=self.copy_password).grid(row=5, column=1, padx=(8, 0))
        ttk.Checkbutton(self.frame, text="Tampilkan password", variable=self.reveal, command=self.toggle_password).grid(row=6, column=0, sticky="w", pady=(4, 10))
        ttk.Label(self.frame, text="Isi tanggal lahir dan gender sendiri di situs resmi dengan informasi akurat. Salin kandidat ke form, simpan password di password manager, lalu lakukan Sign Up dan verifikasi sendiri.", wraplength=450).grid(row=7, column=0, columnspan=2, sticky="w", pady=(4, 12))
        ttk.Label(self.frame, text="Password tidak disimpan atau dicatat aplikasi. Clipboard dapat disimpan oleh Windows atau aplikasi lain.", wraplength=450).grid(row=8, column=0, columnspan=2, sticky="w", pady=(0, 12))
        ttk.Button(self.frame, text="Buka halaman resmi", command=self.open_official).grid(row=9, column=0, sticky="w")
        ttk.Button(self.frame, text="Tutup", command=self.close).grid(row=9, column=1, sticky="e")
        self.grab_set()

    def toggle_password(self):
        self.password_entry.configure(show="" if self.reveal.get() else "•")

    def copy_username(self):
        if not self.username.get():
            return
        self.clipboard_clear()
        self.clipboard_append(self.username.get())
        self.update_idletasks()

    def copy_password(self):
        if not self.password.get():
            return
        if not messagebox.askyesno("Salin password?", "Clipboard mungkin tersedia untuk aplikasi lain atau riwayat clipboard. Lanjutkan hanya jika diperlukan.", parent=self):
            return
        self.clipboard_clear()
        self.clipboard_append(self.password.get())
        self.update_idletasks()

    def close(self):
        self.password.set("")
        self.username.set("")
        self.destroy()
