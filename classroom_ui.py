"""Tkinter classroom dashboard; opens official pages only on explicit request."""
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox, filedialog
from classroom import (add_class, counts, export_csv, load_roster, next_pending,
                       save_roster, set_status, suggest_username)

LABELS = {"pending": "Belum siap", "ready": "Siap (manual)", "blocked": "Terblokir"}


class ClassroomWindow(tk.Toplevel):
    def __init__(self, parent, path, open_registration):
        super().__init__(parent)
        self.path = path
        self.open_registration = open_registration
        self.title("Hiruna | Class Registration Assistant")
        self.geometry("900x670")
        self.minsize(740, 590)
        try:
            self.data = load_roster(path)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Data kelas tidak dapat dibaca", f"File tidak ditimpa.\n{path}\n{exc}", parent=self)
            self.destroy()
            return
        self.columnconfigure(0, weight=1)
        self.rowconfigure(4, weight=1)
        title = ttk.Frame(self, padding=(18, 12))
        title.grid(row=0, column=0, sticky="ew")
        ttk.Label(title, text="Class Registration Assistant", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(title, text="Kelola kesiapan peserta lomba • registrasi dan verifikasi oleh peserta/wali").pack(anchor="w")
        form = ttk.LabelFrame(self, text="Tambah kelas", padding=10)
        form.grid(row=1, column=0, padx=18, sticky="ew")
        form.columnconfigure(1, weight=1)
        self.name = tk.StringVar()
        self.count = tk.StringVar(value="30")
        ttk.Label(form, text="Label kelas").grid(row=0, column=0, padx=(0, 6))
        ttk.Entry(form, textvariable=self.name).grid(row=0, column=1, sticky="ew")
        ttk.Label(form, text="Peserta").grid(row=0, column=2, padx=8)
        ttk.Spinbox(form, from_=1, to=500, textvariable=self.count, width=7).grid(row=0, column=3)
        ttk.Button(form, text="Tambah", command=self.create).grid(row=0, column=4, padx=(10, 0))
        options = ttk.Frame(self, padding=(18, 12, 18, 4))
        options.grid(row=2, column=0, sticky="ew")
        options.columnconfigure(1, weight=1)
        ttk.Label(options, text="Kelas aktif").grid(row=0, column=0, padx=(0, 8))
        self.choice = ttk.Combobox(options, state="readonly")
        self.choice.grid(row=0, column=1, sticky="ew")
        self.choice.bind("<<ComboboxSelected>>", lambda event: self.refresh())
        ttk.Button(options, text="Export CSV", command=self.export).grid(row=0, column=2, padx=(8, 0))
        stats = ttk.Frame(self, padding=(18, 4))
        stats.grid(row=3, column=0, sticky="ew")
        self.stats = ttk.Label(stats, text="")
        self.stats.pack(anchor="w")
        self.bar = ttk.Progressbar(stats, maximum=1)
        self.bar.pack(fill="x", pady=6)
        table = ttk.Frame(self, padding=(18, 0))
        table.grid(row=4, column=0, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(table, columns=("id", "status"), show="headings", selectmode="browse")
        self.tree.heading("id", text="Nomor peserta")
        self.tree.heading("status", text="Status")
        self.tree.column("id", width=160, stretch=False)
        self.tree.column("status", width=250)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table, command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_selection)
        self.tree.tag_configure("ready", foreground="#16803b")
        self.tree.tag_configure("blocked", foreground="#b45309")
        actions = ttk.LabelFrame(self, text="Peserta terpilih", padding=10)
        actions.grid(row=5, column=0, padx=18, pady=10, sticky="ew")
        self.selected = ttk.Label(actions, text="Pilih peserta")
        self.selected.pack(anchor="w")
        row = ttk.Frame(actions)
        row.pack(fill="x", pady=5)
        self.open_btn = ttk.Button(row, text="Buka Roblox resmi", command=self.open_site)
        self.open_btn.pack(side="left")
        self.suggest_btn = ttk.Button(row, text="Saran username", command=self.suggest)
        self.suggest_btn.pack(side="left", padx=6)
        self.suggestion = tk.StringVar()
        self.entry = ttk.Entry(row, textvariable=self.suggestion, state="readonly", width=23)
        self.entry.pack(side="left")
        self.copy_btn = ttk.Button(row, text="Salin", command=self.copy_suggestion)
        self.copy_btn.pack(side="left", padx=6)
        status_row = ttk.Frame(actions)
        status_row.pack(fill="x", pady=4)
        self.status_buttons = []
        for status, label in (("ready", "Catat siap"), ("blocked", "Catat terblokir"), ("pending", "Reset status")):
            btn = ttk.Button(status_row, text=label, command=lambda s=status: self.record(s))
            btn.pack(side="left", padx=(0, 5))
            self.status_buttons.append(btn)
        self.next_btn = ttk.Button(status_row, text="Pilih berikutnya", command=self.advance)
        self.next_btn.pack(side="right")
        ttk.Label(self, text="Gunakan data usia sebenarnya. Jangan simpan password di sini. Jika diblokir, hentikan proses.", wraplength=700).grid(row=6, column=0, padx=18, pady=(0, 12), sticky="w")
        self.refresh_classes()

    def active(self):
        index = self.choice.current()
        return (index, self.data["classes"][index]) if index >= 0 else (-1, None)

    def chosen(self):
        ids = self.tree.selection()
        return int(ids[0]) if ids else None

    def commit(self, candidate):
        try:
            save_roster(candidate, self.path)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Gagal menyimpan", str(exc), parent=self)
            return False
        self.data = candidate
        return True

    def create(self):
        try:
            candidate = add_class(self.data, self.name.get(), int(self.count.get()))
        except ValueError as exc:
            messagebox.showwarning("Input kelas", str(exc), parent=self)
            return
        if self.commit(candidate):
            self.name.set("")
            self.refresh_classes(len(self.data["classes"]) - 1)

    def refresh_classes(self, index=0):
        self.choice.configure(values=[c["name"] for c in self.data["classes"]])
        if self.data["classes"]:
            self.choice.current(index)
        else:
            self.choice.set("")
        self.refresh()

    def refresh(self, select=None):
        self.tree.delete(*self.tree.get_children())
        self.suggestion.set("")
        _, item = self.active()
        if item:
            totals = counts(item)
            total = len(item["participants"])
            self.stats.configure(text=f"Total {total}    |    Siap {totals['ready']}    |    Belum siap {totals['pending']}    |    Terblokir {totals['blocked']}")
            self.bar.configure(maximum=total, value=totals["ready"])
            for number, status in enumerate(item["participants"], 1):
                self.tree.insert("", "end", iid=str(number), values=(f"{number:03d}", LABELS[status]), tags=(status,))
            if select:
                self.select(select)
        else:
            self.stats.configure(text="Belum ada kelas. Tambahkan kelas untuk mulai.")
            self.bar.configure(maximum=1, value=0)
        self.on_selection()

    def select(self, number):
        self.tree.selection_set(str(number))
        self.tree.focus(str(number))
        self.tree.see(str(number))

    def on_selection(self, event=None):
        self.suggestion.set("")
        number = self.chosen()
        _, item = self.active()
        status = item["participants"][number - 1] if item and number else None
        self.selected.configure(text=f"Peserta {number:03d} — {LABELS[status]}" if status else "Pilih peserta")
        for btn in self.status_buttons:
            btn.configure(state="normal" if status else "disabled")
        for btn in (self.open_btn, self.suggest_btn):
            btn.configure(state="normal" if status == "pending" else "disabled")
        self.copy_btn.configure(state="disabled")
        self.next_btn.configure(state="normal" if item and next_pending(item) is not None else "disabled")

    def suggest(self):
        self.suggestion.set(suggest_username())
        self.copy_btn.configure(state="normal")

    def copy_suggestion(self):
        if self.suggestion.get():
            self.clipboard_clear()
            self.clipboard_append(self.suggestion.get())

    def open_site(self):
        number = self.chosen()
        _, item = self.active()
        if not item or not number or item["participants"][number - 1] != "pending":
            return
        if messagebox.askyesno("Registrasi individual", "Buka halaman resmi? Peserta/wali melengkapi data yang benar dan verifikasi secara manual. Jangan mengulang jika diblokir.", parent=self):
            self.open_registration()

    def record(self, status):
        index, item = self.active()
        number = self.chosen()
        if not item or not number:
            return
        prompt = {"ready": "Peserta telah mengonfirmasi akun siap digunakan?",
                  "blocked": "Catat bahwa peserta terblokir? Jangan lanjut mencoba registrasi otomatis.",
                  "pending": "Reset status lokal peserta ini? Akun Roblox tidak berubah."}[status]
        if messagebox.askyesno("Konfirmasi manual", prompt, parent=self):
            if self.commit(set_status(self.data, index, number, status)):
                self.refresh(number)

    def advance(self):
        _, item = self.active()
        if item:
            number = next_pending(item, self.chosen() or 0)
            if number:
                self.select(number)

    def export(self):
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            try:
                if self.path.resolve() == Path(path).resolve():
                    raise ValueError("Pilih file lain, bukan file data kelas.")
                export_csv(self.data, path)
                messagebox.showinfo("Export", "CSV kesiapan peserta disimpan.", parent=self)
            except (ValueError, OSError) as exc:
                messagebox.showerror("Export gagal", str(exc), parent=self)
