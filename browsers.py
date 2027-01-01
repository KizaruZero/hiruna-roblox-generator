"""Normal, user-initiated browser launching; no browser automation or profiles."""
import json
import os
from pathlib import Path
import shutil
import sys
import subprocess
import tempfile
import webbrowser
from dataclasses import dataclass
from logging.handlers import RotatingFileHandler
import logging

BROWSERS = {
    "Chrome": ("chrome.exe", "Google/Chrome/Application/chrome.exe"),
    "Brave": ("brave.exe", "BraveSoftware/Brave-Browser/Application/brave.exe"),
    "Edge": ("msedge.exe", "Microsoft/Edge/Application/msedge.exe"),
    "Firefox": ("firefox.exe", "Mozilla Firefox/firefox.exe"),
}
CHOICES = (*BROWSERS, "Windows Default", "Custom")
URLS = {
    "registered": "https://www.roblox.com/",
    "relogin": "https://www.roblox.com/login",
    "played": "https://www.roblox.com/discover",
}


@dataclass(frozen=True)
class Settings:
    browser: str
    custom_path: str = ""


def executable(path):
    """Only existing, absolute .exe file paths; never shell commands or flags."""
    candidate = Path(path)
    if not candidate.is_absolute() or candidate.suffix.lower() != ".exe" or not candidate.is_file():
        raise ValueError("Pilih file executable browser (.exe) yang valid.")
    return str(candidate)


def registry_candidates(exe):
    if sys.platform != "win32":
        return []
    import winreg
    paths = []
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for view in (0, winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
            try:
                with winreg.OpenKey(hive, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths" + chr(92) + exe, 0, winreg.KEY_READ | view) as key:
                    value, kind = winreg.QueryValueEx(key, None)
                    if isinstance(value, str):
                        paths.append(os.path.expandvars(value.strip('"')))
            except OSError:
                pass
    return paths


def detect_browsers():
    """Check standard Windows install paths, App Paths registry, and PATH."""
    found = {}
    if sys.platform != "win32":
        return found
    for name, (exe, relative) in BROWSERS.items():
        roots = [os.environ.get(key) for key in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432")]
        candidates = list(registry_candidates(exe))
        candidates += [str(Path(root) / relative) for root in roots if root]
        in_path = shutil.which(exe)
        if in_path:
            candidates.append(in_path)
        for candidate in candidates:
            try:
                found[name] = executable(candidate)
                break
            except (ValueError, OSError):
                continue
    return found


def default_settings(detected):
    return Settings("Chrome" if "Chrome" in detected else "Windows Default")


def load_settings(path, detected):
    path = Path(path)
    if not path.exists():
        return default_settings(detected)
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Format pengaturan tidak didukung.")
    browser, custom = data.get("browser"), data.get("custom_path", "")
    if browser not in CHOICES or not isinstance(custom, str):
        raise ValueError("Pengaturan browser tidak valid.")
    return Settings(browser, custom)


def save_settings(settings, path):
    if settings.browser not in CHOICES or not isinstance(settings.custom_path, str):
        raise ValueError("Pengaturan browser tidak valid.")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".settings-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump({"version": 1, "browser": settings.browser, "custom_path": settings.custom_path}, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def launch_browser(settings, detected, step):
    """Open one fixed official page on explicit user click, with default profile."""
    if step not in URLS:
        raise ValueError("Halaman tidak dikenal.")
    if settings.browser == "Windows Default":
        if not webbrowser.open(URLS[step], new=2):
            raise RuntimeError("Browser default tidak tersedia.")
        return
    if settings.browser == "Custom":
        path = executable(settings.custom_path)
    elif settings.browser in BROWSERS:
        if settings.browser not in detected:
            raise ValueError("Browser pilihan tidak ditemukan. Periksa instalasinya atau pilih browser secara manual.")
        path = executable(detected[settings.browser])
    else:
        raise ValueError("Pilihan browser tidak valid.")
    subprocess.Popen([path, URLS[step]], shell=False)


def create_logger(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # A private, non-propagating logger; no browser URLs, paths or credentials.
    logger = logging.Logger("hiruna.diagnostics", level=logging.INFO)
    handler = RotatingFileHandler(path, maxBytes=128 * 1024, backupCount=2, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    logger.addHandler(handler)
    return logger


def log_event(logger, browser, event, step="-", outcome="-"):
    """Allow-list values so free-text, paths, URLs and secrets never enter logs."""
    valid_browser = browser if browser in CHOICES else "unknown"
    if event not in ("launch", "manual_checkpoint", "selection", "reset", "settings_error"):
        raise ValueError("Unknown diagnostic event")
    if step not in ("-", *URLS) or outcome not in ("-", "requested", "error", "passed", "blocked", "saved"):
        raise ValueError("Unknown diagnostic field")
    logger.info("event=%s selected_browser=%s checkpoint=%s outcome=%s", event, valid_browser, step, outcome)
