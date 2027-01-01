# Hiruna — Roblox Account PoC (Phase 0.1)

A local, single-account guided acceptance test to establish whether a legitimate Roblox account can be registered, signed into again, and used to play through the official Roblox client.

## Windows

1. Install Python 3.10 or newer with Tkinter from https://www.python.org/downloads/windows/ (standard installer).
2. Download or clone this repository.
3. Double-click `Run_Windows.bat`. Alternatively run `python app.py`. Select your browser before opening any page.
4. Follow the three checkpoints in order. Register manually, provide truthful details, complete any platform-requested security checks yourself, log out and sign in again, then enter an experience via the official Roblox Player.
5. Only mark a checkpoint as passed after actually observing success. If blocked, record that outcome rather than retrying repeatedly.

No dependencies beyond Python's standard library. The app opens official Roblox pages in the explicitly selected browser using its normal profile. It never reads website credentials, cookies, or browser data; it does not submit registration/login forms, automate in-game activity, run multiple accounts, or generate account inventories. Save passwords with your browser/OS password manager.

## Phase 0.1 — Browser selector and diagnostics

- Chrome is the initial selection when installed; otherwise Windows Default is used. Subsequent selections persist locally.
- Chrome, Brave, Edge, and Firefox detection uses the normal Windows installation directories, App Paths registry, and PATH. Use **Deteksi ulang** after installing a browser.
- **Pilih .exe** allows a manually selected trusted browser executable when auto-detection misses it. No extra command-line flags, profile changes or automated browser interactions are used.
- Missing browsers display an error. There are no automatic fallbacks or retries. The app does not change the Windows default browser.
- Browser settings: `%LOCALAPPDATA%\RobloxAccountPoC\settings.json`. Diagnostics: `%LOCALAPPDATA%\RobloxAccountPoC\diagnostics.log` (rotating local log). **Buka folder hasil** opens this directory. Only the selected browser, action, checkpoint, timestamp, and outcome are logged. A launch request is not proof that the website opened or that a verification succeeded.
- Never use diagnostics to infer how to defeat platform verification. Complete checks manually; if blocked, record the observed outcome and stop. Do not share credentials or browser profile data.

## Local registration preparation

Use **Siapkan username & password** in the registration checkpoint to prepare one candidate username and a randomly generated 20-character password. Both fields may be edited locally. You can explicitly copy either field, with a warning before copying the password. The dialog does not access Roblox, inspect webpage fields, or auto-fill or submit any web forms. Enter your accurate birth date and gender directly on Roblox, complete any verification manually, and save your password in your password manager. The candidate username has not been checked for availability. The dialog never writes credentials to disk or diagnostic logs; the operating system's clipboard history may retain copied text.

## Verification and limitations

- Result is **manual user attestation**, not proof from Roblox's server.
- The app stores checkpoint status, timestamps, local browser preferences (including any selected executable path), and diagnostic events; no Roblox account credentials or personal account data. Output: `%LOCALAPPDATA%\RobloxAccountPoC\result.json` on Windows.
- Local unit tests: `python -m unittest discover -s tests -v`.
- See [Phase 0 checklist](docs/PHASE0.md) for the acceptance criteria and [policy notes](docs/RESEARCH.md) for the official sources.
- Actual Windows execution and live account registration, login, and gameplay still require user testing.

This is not a bulk-account generator or an integration with bot-farming services. Roblox's policies prohibit automated account creation at scale, automated CAPTCHA solving, and credential selling. No official bulk account creation API has been validated.
