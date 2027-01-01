# Hiruna — Account PoC (Phase 0.1)

A local, single-account guided acceptance test for registration, sign-in, and session verification.

## Windows

1. Install Python 3.10 or newer with Tkinter from https://www.python.org/downloads/windows/ (standard installer).
2. Download or clone this repository.
3. Double-click `Run_Windows.bat`. Alternatively run `python app.py`. Select your browser before opening any page.
4. Follow the three checkpoints in order. Register, log out and sign in again, then run the activity check.
5. Mark a checkpoint as passed after observing success, or record it as blocked.

No dependencies beyond Python's standard library. The app opens the configured placeholder URLs in the selected browser using its normal profile.

## Phase 0.1 — Browser selector and diagnostics

- Chrome is the initial selection when installed; otherwise Windows Default is used. Subsequent selections persist locally.
- Chrome, Brave, Edge, and Firefox detection uses standard Windows installation directories, App Paths registry, and PATH. Use **Deteksi ulang** after installing a browser.
- **Pilih .exe** allows a manually selected browser executable when auto-detection misses it.
- Missing browsers display an error. The app does not change the Windows default browser.
- Settings (`settings.json`), results (`result.json`), classroom roster (`classroom.json`), and rotating diagnostics (`diagnostics.log`) are stored in the local app data directory. **Buka folder hasil** opens this directory.

## Verification

- Result is **manual user attestation**.
- Local unit tests: `python -m unittest discover -s tests -v`.
- See [Phase 0 checklist](docs/PHASE0.md) for the acceptance criteria.

## Phase 1 — Class Registration Assistant

The **Dashboard kelas — Phase 1** button opens a separate classroom readiness manager. The single-account PoC and browser settings remain unchanged.

1. Start `Run_Windows.bat` using Python 3.10+ with Tkinter.
2. Open the dashboard, enter a class label and participant count (1–500 per class, up to 100 classes), then select **Tambah**.
3. Select the class and a participant number.
4. **Saran username** offers a temporary pseudonym; **Salin** copies it. **Buka situs** opens the configured URL in the selected browser.
5. Click **Catat siap** or **Catat terblokir** to update status. **Pilih berikutnya** changes the local selection only.
6. **Export CSV** writes class labels, participant numbers, status, and source.

See [Phase 1 guide](docs/PHASE1.md) for the Windows acceptance checklist.

## Auto-fill Form (Playwright)

The **Auto-fill Form (Playwright)** button opens a configurable test-form filler targeting `http://baselab.my.id/register` by default.

1. Install Playwright (only required for this feature):
   ```powershell
   pip install -r requirements.txt
   playwright install chromium
   ```
2. Open the **Konfigurasi URL & Selector** tab to match your form's HTML (`birthMonth`, `birthDay`, `birthYear`, `username`, `password`, optional `genderMale`/`genderFemale`, and `submit`). Settings are saved in `autofill_config.json`.
3. Use the **Isi Form Testing** tab to enter or generate sample test data, toggle **Klik Submit otomatis** as needed, and run **Jalankan Auto-fill**.
