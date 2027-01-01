"""Guided acceptance test for a single account."""
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from browsers import (CHOICES, URLS, Settings, detect_browsers, default_settings,
                      load_settings, save_settings, launch_browser, executable, create_logger, log_event)
from workflow import Workflow, STEPS, load, save
from classroom_ui import ClassroomWindow
from autofill_ui import AutofillWindow

DETAILS = {
    "registered": (
        "01  Registrasi",
        "Buka situs, isi informasi yang diperlukan dan selesaikan verifikasi jika diminta. "
        "Tandai berhasil hanya setelah akun yang baru terdaftar tampil.",
        "Buka situs",
    ),
    "relogin": (
        "02  Login ulang",
        "Keluar dari akun, lalu login kembali secara manual. "
        "Pastikan akun yang sama berhasil dibuka. Simpan password melalui pengelola password browser.",
        "Buka halaman login",
    ),
    "played": (
        "03  Uji aktivitas",
        "Pilih konten yang tersedia dan coba akses secara normal. "
        "Tandai berhasil setelah sesi berhasil dimulai dan berjalan normal.",
        "Buka Discover",
    ),
}
LABELS = {"pending": "Belum diuji", "passed": "Berhasil (manual)", "blocked": "Terblokir"}
BASE = Path(os.getenv("LOCALAPPDATA") or Path.home() / ".local" / "share") / "RobloxAccountPoC"
STATE = BASE / "result.json"
SETTINGS = BASE / "settings.json"
DIAGNOSTICS = BASE / "diagnostics.log"


class App:
    def __init__(self, root):
        self.root = root
        root.title("Hiruna | Account PoC")
        root.geometry("800x740")
        root.minsize(640, 620)
        root.configure(bg="#111827")
        try:
            self.workflow = load(STATE)
        except (ValueError, OSError, AttributeError) as exc:
            messagebox.showerror("Data tidak bisa dibaca", f"File status tidak ditimpa. Periksa {STATE}.\n{type(exc).__name__}")
            root.destroy()
            return
        self.detected = detect_browsers()
        try:
            self.settings = load_settings(SETTINGS, self.detected)
            if not SETTINGS.exists():
                save_settings(self.settings, SETTINGS)
        except (ValueError, OSError):
            self.settings = default_settings(self.detected)
            messagebox.showwarning("Pengaturan", "Pengaturan tidak dapat dibaca. Pilihan awal digunakan untuk sesi ini; file lama belum ditimpa.")
        self.logger = None
        try:
            self.logger = create_logger(DIAGNOSTICS)
        except OSError:
            messagebox.showwarning("Diagnostics", "Log lokal tidak dapat dibuat. Aplikasi tetap dapat dipakai.")
        container = tk.Frame(root, bg="#111827")
        container.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(container, bg="#111827", highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.frame = tk.Frame(self.canvas, bg="#111827", padx=24, pady=14)
        self.window = self.canvas.create_window((0, 0), window=self.frame, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.window, width=e.width))
        self.frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.classroom = None
        self.autofill_win = None
        self.render()

    def open_autofill(self):
        if self.autofill_win is not None and self.autofill_win.winfo_exists():
            self.autofill_win.lift()
            return
        self.autofill_win = AutofillWindow(
            self.root,
            BASE / "autofill_config.json",
            get_browser_state=lambda: (self.settings, self.detected),
        )

    def open_classroom(self):
        if self.classroom is not None and self.classroom.winfo_exists():
            self.classroom.lift()
            return
        self.classroom = ClassroomWindow(self.root, BASE / "classroom.json",
                                         lambda: self.open_url("registered"))

    def diagnostic(self, event, step="-", outcome="-"):
        if self.logger:
            log_event(self.logger, self.settings.browser, event, step, outcome)

    def set_settings(self, settings):
        try:
            save_settings(settings, SETTINGS)
        except (ValueError, OSError):
            self.diagnostic("settings_error", outcome="error")
            messagebox.showwarning("Pengaturan", "Pengaturan tidak dapat disimpan. Pilihan sebelumnya dipertahankan.")
            self.render()
            return
        self.settings = settings
        self.diagnostic("selection", outcome="saved")
        self.render()

    def choose_custom(self):
        path = filedialog.askopenfilename(title="Pilih browser yang Anda percaya", filetypes=[("Browser executable", "*.exe")])
        if not path:
            self.render()
            return
        try:
            path = executable(path)
        except (ValueError, OSError):
            messagebox.showwarning("Browser", "Pilih file executable (.exe) yang valid.")
            self.render()
            return
        self.set_settings(Settings("Custom", path))

    def on_browser_selected(self):
        name = self.browser_choice.get()
        if name == "Custom" and not self.settings.custom_path:
            self.choose_custom()
            return
        self.set_settings(Settings(name, self.settings.custom_path))

    def refresh_browsers(self):
        self.detected = detect_browsers()
        self.render()

    def open_url(self, step):
        try:
            launch_browser(self.settings, self.detected, step)
            self.diagnostic("launch", step, "requested")
        except (OSError, ValueError, RuntimeError):
            self.diagnostic("launch", step, "error")
            messagebox.showwarning(
                "Browser tidak dapat dibuka",
                f"Periksa pilihan dan instalasi browser.\nAlamat: {URLS[step]}",
            )

    def render(self):
        for child in self.frame.winfo_children():
            child.destroy()
        def label(parent, text, size=11, color="#cbd5e1", **kwargs):
            return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                            font=("Segoe UI", size), justify="left", anchor="w", **kwargs)
        label(self.frame, "Hiruna | Account PoC", 23, "#f8fafc").pack(fill="x")
        nav = ttk.Frame(self.frame)
        nav.pack(fill="x", pady=(6, 2))
        ttk.Button(nav, text="Dashboard kelas — Phase 1", command=self.open_classroom).pack(side="left")
        ttk.Button(nav, text="Auto-fill Form (Playwright)", command=self.open_autofill).pack(side="left", padx=8)
        browser_panel = tk.Frame(self.frame, bg="#1f2937", padx=12, pady=9)
        browser_panel.pack(fill="x", pady=(8, 4))
        label(browser_panel, "Browser", 12, "#f8fafc").pack(fill="x")
        tools = ttk.Frame(browser_panel)
        tools.pack(fill="x", pady=3)
        self.browser_choice = tk.StringVar(value=self.settings.browser)
        select = ttk.Combobox(tools, textvariable=self.browser_choice, values=CHOICES, state="readonly", width=19)
        select.pack(side="left")
        select.bind("<<ComboboxSelected>>", lambda e: self.on_browser_selected())
        ttk.Button(tools, text="Pilih .exe", command=self.choose_custom).pack(side="left", padx=6)
        ttk.Button(tools, text="Deteksi ulang", command=self.refresh_browsers).pack(side="left")
        found = ", ".join(self.detected) or "Tidak ada browser terdeteksi"
        label(browser_panel, f"Terdeteksi: {found}", 9, "#94a3b8", wraplength=560).pack(fill="x")
        if self.settings.browser == "Custom":
            label(browser_panel, f"Custom: {Path(self.settings.custom_path).name or 'belum dipilih'}", 9).pack(fill="x")
        elif self.settings.browser not in self.detected and self.settings.browser != "Windows Default":
            label(browser_panel, "Browser pilihan belum terdeteksi.", 9, "#fbbf24").pack(fill="x")
        count = sum(self.workflow.get(s).status == "passed" for s in STEPS)
        label(self.frame, f"Uji satu akun milik sendiri  •  {count}/3 checkpoint", 11).pack(fill="x", pady=(4, 12))
        ttk.Progressbar(self.frame, maximum=3, value=count).pack(fill="x", pady=(0, 12))
        for step in STEPS:
            title, details, button = DETAILS[step]
            panel = tk.Frame(self.frame, bg="#1f2937", padx=13, pady=10)
            panel.pack(fill="x", pady=5)
            status = self.workflow.get(step).status
            label(panel, title, 14, "#f8fafc").pack(fill="x")
            label(panel, LABELS[status], 10, {"pending":"#94a3b8","passed":"#86efac","blocked":"#fbbf24"}[status]).pack(fill="x")
            label(panel, details, 10, wraplength=590).pack(fill="x", pady=(3, 7))
            buttons = ttk.Frame(panel)
            buttons.pack(fill="x")
            enabled = "normal" if self.workflow.available(step) else "disabled"
            ttk.Button(buttons, text=button, state=enabled, command=lambda s=step:self.open_url(s)).pack(side="left")
            ttk.Button(buttons, text="Catat berhasil", state=enabled, command=lambda s=step:self.record(s,"passed")).pack(side="left", padx=5)
            ttk.Button(buttons, text="Catat terblokir", state=enabled, command=lambda s=step:self.record(s,"blocked")).pack(side="left")
        footer = ttk.Frame(self.frame)
        footer.pack(fill="x", pady=(12, 0))
        ttk.Button(footer, text="Buka folder hasil", command=self.open_folder).pack(side="left")
        ttk.Button(footer, text="Reset hasil uji", command=self.reset).pack(side="right")
        label(self.frame, "Laporan berdasarkan konfirmasi pengguna; bukan validasi API atau cookie.", 10).pack(fill="x", pady=(7, 0))
        if self.workflow.complete:
            label(self.frame, "PASS — tiga checkpoint dikonfirmasi pengguna.", 11, "#86efac").pack(fill="x")

    def record(self, step, status):
        if not messagebox.askyesno("Konfirmasi", "Catat hasil yang benar-benar Anda amati? Checkpoint setelah tahap ini akan direset."):
            return
        previous = Workflow.from_dict(self.workflow.to_dict())
        try:
            self.workflow.record(step, status)
            save(self.workflow, STATE)
            self.diagnostic("manual_checkpoint", step, status)
        except (ValueError, OSError) as exc:
            self.workflow = previous
            messagebox.showerror("Gagal menyimpan", str(exc))
        self.render()

    def reset(self):
        if messagebox.askyesno("Reset", "Hapus semua status checkpoint lokal? Data akun tidak berubah."):
            try:
                state = Workflow.new()
                save(state, STATE)
                self.workflow = state
                self.diagnostic("reset")
                self.render()
            except OSError as exc:
                messagebox.showerror("Gagal menyimpan", str(exc))

    def open_folder(self):
        try:
            BASE.mkdir(parents=True, exist_ok=True)
            if os.name == "nt":
                os.startfile(BASE)
            else:
                messagebox.showinfo("Folder hasil", str(BASE))
        except OSError:
            messagebox.showwarning("Folder hasil", "Folder hasil tidak dapat dibuka.")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
