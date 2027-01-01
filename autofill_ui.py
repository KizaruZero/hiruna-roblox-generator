"""Tkinter window for configurable Playwright form auto-fill testing."""
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from autofill import (
    AccountData,
    SELECTOR_KEYS,
    default_config,
    generate_test_account,
    load_config,
    resolve_launch_options,
    run_autofill,
    save_config,
)

SELECTOR_LABELS = {
    "birthMonth": "Bulan lahir",
    "birthDay": "Tanggal lahir",
    "birthYear": "Tahun lahir",
    "username": "Username",
    "password": "Password",
    "genderMale": "Gender Male (opsional)",
    "genderFemale": "Gender Female (opsional)",
    "submit": "Tombol Submit",
}


class AutofillWindow(tk.Toplevel):
    def __init__(self, parent, config_path, get_browser_state=None):
        super().__init__(parent)
        self.config_path = config_path
        self.get_browser_state = get_browser_state
        self.title("Hiruna | Auto-fill Form (Playwright)")
        self.geometry("760x640")
        self.minsize(640, 540)
        self._running = False

        try:
            self.cfg = load_config(config_path)
        except (ValueError, OSError) as exc:
            messagebox.showwarning(
                "Konfigurasi",
                f"Konfigurasi auto-fill tidak terbaca; menggunakan default.\n{exc}",
                parent=self,
            )
            self.cfg = default_config()

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=14, pady=12)

        run_tab = ttk.Frame(notebook, padding=12)
        cfg_tab = ttk.Frame(notebook, padding=12)
        notebook.add(run_tab, text="Isi Form Testing")
        notebook.add(cfg_tab, text="Konfigurasi URL & Selector")

        self._build_run_tab(run_tab)
        self._build_config_tab(cfg_tab)
        self._populate_account(generate_test_account())

    def _build_run_tab(self, parent):
        parent.columnconfigure(1, weight=1)

        form = ttk.LabelFrame(parent, text="Data akun testing", padding=10)
        form.grid(row=0, column=0, columnspan=2, sticky="ew")
        form.columnconfigure(1, weight=1)

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.month_var = tk.StringVar(value="1")
        self.day_var = tk.StringVar(value="15")
        self.year_var = tk.StringVar(value="2000")
        self.gender_var = tk.StringVar(value="")
        self.show_pw = tk.BooleanVar(value=True)
        self.auto_submit = tk.BooleanVar(value=False)
        self.headless = tk.BooleanVar(value=False)
        self.use_selected_browser = tk.BooleanVar(value=True)

        ttk.Label(form, text="Username").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
        ttk.Entry(form, textvariable=self.username_var).grid(row=0, column=1, columnspan=3, sticky="ew", pady=3)

        ttk.Label(form, text="Password").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
        self.pw_entry = ttk.Entry(form, textvariable=self.password_var, show="")
        self.pw_entry.grid(row=1, column=1, columnspan=2, sticky="ew", pady=3)
        ttk.Checkbutton(
            form,
            text="Tampilkan",
            variable=self.show_pw,
            command=lambda: self.pw_entry.configure(show="" if self.show_pw.get() else "*"),
        ).grid(row=1, column=3, padx=(8, 0), sticky="w")

        ttk.Label(form, text="Tanggal lahir").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=3)
        birth_row = ttk.Frame(form)
        birth_row.grid(row=2, column=1, columnspan=3, sticky="w", pady=3)
        ttk.Label(birth_row, text="Bulan").pack(side="left")
        ttk.Entry(birth_row, textvariable=self.month_var, width=5).pack(side="left", padx=(4, 10))
        ttk.Label(birth_row, text="Hari").pack(side="left")
        ttk.Entry(birth_row, textvariable=self.day_var, width=5).pack(side="left", padx=(4, 10))
        ttk.Label(birth_row, text="Tahun").pack(side="left")
        ttk.Entry(birth_row, textvariable=self.year_var, width=7).pack(side="left", padx=(4, 0))

        ttk.Label(form, text="Gender (opsional)").grid(row=3, column=0, sticky="w", padx=(0, 8), pady=3)
        ttk.Combobox(
            form,
            textvariable=self.gender_var,
            values=("", "male", "female"),
            state="readonly",
            width=12,
        ).grid(row=3, column=1, sticky="w", pady=3)

        opts = ttk.Frame(parent)
        opts.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 4))
        ttk.Checkbutton(opts, text="Klik Submit otomatis", variable=self.auto_submit).pack(side="left", padx=(0, 14))
        ttk.Checkbutton(opts, text="Headless (tanpa jendela browser)", variable=self.headless).pack(side="left", padx=(0, 14))
        ttk.Checkbutton(
            opts,
            text="Gunakan browser pilihan aplikasi",
            variable=self.use_selected_browser,
            command=self._update_browser_label,
        ).pack(side="left")

        self.browser_info_var = tk.StringVar()
        ttk.Label(parent, textvariable=self.browser_info_var, foreground="#64748b").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(0, 6)
        )
        self._update_browser_label()

        btns = ttk.Frame(parent)
        btns.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(4, 10))
        ttk.Button(btns, text="Generate data acak", command=self._on_generate).pack(side="left")
        self.run_btn = ttk.Button(btns, text="Jalankan Auto-fill", command=self._on_run)
        self.run_btn.pack(side="left", padx=8)

        log_frame = ttk.LabelFrame(parent, text="Log proses", padding=6)
        log_frame.grid(row=4, column=0, columnspan=2, sticky="nsew")
        parent.rowconfigure(4, weight=1)
        self.log_text = tk.Text(log_frame, height=12, state="disabled", wrap="word")
        self.log_text.pack(fill="both", expand=True)

    def _build_config_tab(self, parent):
        parent.columnconfigure(1, weight=1)

        ttk.Label(parent, text="URL Registrasi").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        self.url_var = tk.StringVar(value=self.cfg["register_url"])
        ttk.Entry(parent, textvariable=self.url_var).grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(parent, text="Timeout (ms)").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        self.timeout_var = tk.StringVar(value=str(self.cfg["timeout_ms"]))
        ttk.Entry(parent, textvariable=self.timeout_var, width=10).grid(row=1, column=1, sticky="w", pady=4)

        sel_frame = ttk.LabelFrame(parent, text="CSS Selectors (pisahkan fallback dengan koma)", padding=10)
        sel_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 8))
        sel_frame.columnconfigure(1, weight=1)

        self.selector_vars = {}
        for idx, key in enumerate(SELECTOR_KEYS):
            ttk.Label(sel_frame, text=SELECTOR_LABELS[key]).grid(row=idx, column=0, sticky="w", padx=(0, 8), pady=3)
            var = tk.StringVar(value=self.cfg["selectors"].get(key, ""))
            self.selector_vars[key] = var
            ttk.Entry(sel_frame, textvariable=var).grid(row=idx, column=1, sticky="ew", pady=3)

        actions = ttk.Frame(parent)
        actions.grid(row=3, column=0, columnspan=2, sticky="ew", pady=6)
        ttk.Button(actions, text="Simpan Konfigurasi", command=self._save_cfg).pack(side="left")
        ttk.Button(actions, text="Reset Default", command=self._reset_cfg).pack(side="left", padx=8)

        ttk.Label(
            parent,
            text=f"File konfigurasi: {self.config_path}",
            foreground="#64748b",
            wraplength=680,
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def _populate_account(self, account):
        self.username_var.set(account.username)
        self.password_var.set(account.password)
        self.month_var.set(account.birth_month)
        self.day_var.set(account.birth_day)
        self.year_var.set(account.birth_year)
        self.gender_var.set(account.gender)

    def _on_generate(self):
        self._populate_account(generate_test_account(self.gender_var.get()))

    def _collect_cfg(self):
        return {
            "version": 1,
            "register_url": self.url_var.get().strip(),
            "timeout_ms": int(self.timeout_var.get().strip()),
            "selectors": {k: v.get().strip() for k, v in self.selector_vars.items()},
        }

    def _save_cfg(self):
        try:
            saved = save_config(self._collect_cfg(), self.config_path)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Gagal menyimpan konfigurasi", str(exc), parent=self)
            return
        self.cfg = saved
        messagebox.showinfo("Tersimpan", "Konfigurasi auto-fill berhasil disimpan.", parent=self)

    def _reset_cfg(self):
        cfg = default_config()
        self.url_var.set(cfg["register_url"])
        self.timeout_var.set(str(cfg["timeout_ms"]))
        for key, var in self.selector_vars.items():
            var.set(cfg["selectors"][key])
        self.cfg = cfg

    def _append_log(self, message):
        def _write():
            if not self.winfo_exists():
                return
            self.log_text.configure(state="normal")
            self.log_text.insert("end", message + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")

        self.after(0, _write)

    def _current_launch_options(self):
        settings, detected = (None, {})
        if self.get_browser_state is not None:
            settings, detected = self.get_browser_state()
        return resolve_launch_options(settings, detected, self.use_selected_browser.get())

    def _update_browser_label(self):
        _, label = self._current_launch_options()
        self.browser_info_var.set(f"Browser: {label} (profil sementara/terisolasi)")

    def _on_run(self):
        if self._running:
            return
        try:
            cfg = self._collect_cfg()
        except ValueError as exc:
            messagebox.showwarning("Konfigurasi", str(exc), parent=self)
            return
        account = AccountData(
            username=self.username_var.get().strip(),
            password=self.password_var.get(),
            birth_month=self.month_var.get().strip(),
            birth_day=self.day_var.get().strip(),
            birth_year=self.year_var.get().strip(),
            gender=self.gender_var.get().strip(),
        )
        if not account.username or not account.password:
            messagebox.showwarning("Data kurang", "Username dan Password wajib diisi.", parent=self)
            return

        launch_options, browser_label = self._current_launch_options()
        self._update_browser_label()

        self._running = True
        self.run_btn.configure(state="disabled")
        self._append_log("--- Memulai auto-fill ---")

        submit = self.auto_submit.get()
        headless = self.headless.get()

        def worker():
            try:
                run_autofill(
                    cfg,
                    account,
                    submit=submit,
                    headless=headless,
                    keep_open=not headless,
                    status_cb=self._append_log,
                    launch_options=launch_options,
                    browser_label=browser_label,
                )
            except Exception as exc:
                self._append_log(f"[ERROR] {exc}")
            finally:
                def _done():
                    self._running = False
                    if self.winfo_exists():
                        self.run_btn.configure(state="normal")

                self.after(0, _done)

        threading.Thread(target=worker, daemon=True).start()

