# Hiruna — Roblox Account PoC (Phase 0)

A local, single-account guided acceptance test to establish whether a legitimate Roblox account can be registered, signed into again, and used to play through the official Roblox client.

## Windows

1. Install Python 3.10 or newer with Tkinter from https://www.python.org/downloads/windows/ (standard installer).
2. Download or clone this repository.
3. Double-click `Run_Windows.bat`. Alternatively run `python app.py`.
4. Follow the three checkpoints in order. Register manually, provide truthful details, complete any platform-requested security checks yourself, log out and sign in again, then enter an experience via the official Roblox Player.
5. Only mark a checkpoint as passed after actually observing success. If blocked, record that outcome rather than retrying repeatedly.

No dependencies beyond Python's standard library. The app opens official Roblox pages in your default browser only. It never reads or collects credentials, cookies, or browser data; it does not submit registration/login forms, automate in-game activity, run multiple accounts, or generate account inventories. Save passwords with your browser/OS password manager.

## Verification and limitations

- Result is **manual user attestation**, not proof from Roblox's server.
- The app stores just checkpoint status and timestamps, not personal data. Output: `%LOCALAPPDATA%\RobloxAccountPoC\result.json` on Windows.
- Local unit tests: `python -m unittest discover -s tests -v`.
- See [Phase 0 checklist](docs/PHASE0.md) for the acceptance criteria and [policy notes](docs/RESEARCH.md) for the official sources.
- Actual Windows execution and live account registration, login, and gameplay still require user testing.

This is not a bulk-account generator or an integration with bot-farming services. Roblox's policies prohibit automated account creation at scale, automated CAPTCHA solving, and credential selling. No official bulk account creation API has been validated.
