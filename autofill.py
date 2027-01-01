"""Configurable Playwright form auto-fill helper for testing registration flows."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import secrets
import string
import tempfile

DEFAULT_CONFIG = {
    "version": 1,
    "register_url": "http://baselab.my.id/register",
    "timeout_ms": 15000,
    "selectors": {
        "birthMonth": '#MonthDropdown, select[name="birthdayMonth"]',
        "birthDay": '#DayDropdown, select[name="birthdayDay"]',
        "birthYear": '#YearDropdown, select[name="birthdayYear"]',
        "username": '#signup-username, input[name="signupUsername"]',
        "password": '#signup-password, input[name="signupPassword"]',
        "genderMale": '#MaleButton, button[title="Male"]',
        "genderFemale": '#FemaleButton, button[title="Female"]',
        "submit": '#signup-button, button[type="submit"]',
    },
}

SELECTOR_KEYS = tuple(DEFAULT_CONFIG["selectors"].keys())
VALID_GENDERS = ("", "male", "female")
MONTH_VALUES = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
MONTH_ALIASES = {
    "1": "Jan", "01": "Jan", "jan": "Jan", "january": "Jan", "januari": "Jan",
    "2": "Feb", "02": "Feb", "feb": "Feb", "february": "Feb", "februari": "Feb", "pebruari": "Feb",
    "3": "Mar", "03": "Mar", "mar": "Mar", "march": "Mar", "maret": "Mar",
    "4": "Apr", "04": "Apr", "apr": "Apr", "april": "Apr",
    "5": "May", "05": "May", "may": "May", "mei": "May",
    "6": "Jun", "06": "Jun", "jun": "Jun", "june": "Jun", "juni": "Jun",
    "7": "Jul", "07": "Jul", "jul": "Jul", "july": "Jul", "juli": "Jul",
    "8": "Aug", "08": "Aug", "aug": "Aug", "august": "Aug", "agu": "Aug", "ags": "Aug", "agustus": "Aug",
    "9": "Sep", "09": "Sep", "sep": "Sep", "sept": "Sep", "september": "Sep",
    "10": "Oct", "oct": "Oct", "october": "Oct", "okt": "Oct", "oktober": "Oct",
    "11": "Nov", "nov": "Nov", "november": "Nov",
    "12": "Dec", "dec": "Dec", "december": "Dec", "des": "Dec", "desember": "Dec",
}


def normalize_birth_month(value):
    """Normalize month input (1/01, EN/ID short or full name) to 3-letter EN value."""
    raw = str(value).strip()
    if not raw:
        return ""
    key = raw.lower()
    if key in MONTH_ALIASES:
        return MONTH_ALIASES[key]
    if key.isdigit():
        num = int(key)
        if 1 <= num <= 12:
            return MONTH_VALUES[num - 1]
    return raw


def normalize_birth_day(value):
    """Normalize day input to 2-digit zero-padded string (01..31)."""
    raw = str(value).strip()
    if not raw:
        return ""
    if raw.isdigit():
        num = int(raw)
        if 1 <= num <= 31:
            return f"{num:02d}"
    return raw


def normalize_birth_year(value):
    """Normalize year input to trimmed 4-digit string."""
    raw = str(value).strip()
    if not raw:
        return ""
    if raw.isdigit() and len(raw) == 4:
        return raw
    return raw


@dataclass
class AccountData:
    username: str
    password: str
    birth_month: str = "Jan"
    birth_day: str = "15"
    birth_year: str = "2000"
    gender: str = ""


def default_config():
    return {
        "version": 1,
        "register_url": DEFAULT_CONFIG["register_url"],
        "timeout_ms": DEFAULT_CONFIG["timeout_ms"],
        "selectors": dict(DEFAULT_CONFIG["selectors"]),
    }


def validate_config(data):
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Format konfigurasi auto-fill tidak valid.")
    url = data.get("register_url", "")
    if not isinstance(url, str) or not url.strip().startswith(("http://", "https://")):
        raise ValueError("URL registrasi harus diawali http:// atau https://.")
    timeout = data.get("timeout_ms", DEFAULT_CONFIG["timeout_ms"])
    if type(timeout) is not int or not 1000 <= timeout <= 120000:
        raise ValueError("timeout_ms harus antara 1000 dan 120000.")
    selectors = data.get("selectors")
    if not isinstance(selectors, dict):
        raise ValueError("Bagian selectors harus berupa objek JSON.")
    clean_selectors = {}
    for key in SELECTOR_KEYS:
        value = selectors.get(key, "")
        if not isinstance(value, str):
            raise ValueError(f"Selector '{key}' harus berupa teks.")
        clean_selectors[key] = value.strip()
    return {
        "version": 1,
        "register_url": url.strip(),
        "timeout_ms": timeout,
        "selectors": clean_selectors,
    }


def load_config(path):
    path = Path(path)
    if not path.exists():
        return default_config()
    with path.open(encoding="utf-8") as handle:
        return validate_config(json.load(handle))


def save_config(data, path):
    clean = validate_config(data)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".autofill-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(clean, handle, indent=2, ensure_ascii=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return clean


def generate_test_account(gender=""):
    """Generate sample account data for local/staging form testing."""
    prefix = secrets.choice(("TestUser", "DemoAcct", "DevQa", "BaseLab"))
    username = f"{prefix}{secrets.randbelow(900000) + 100000}"
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    password = (
        secrets.choice(string.ascii_uppercase)
        + secrets.choice(string.ascii_lowercase)
        + secrets.choice(string.digits)
        + secrets.choice("!@#$%")
        + "".join(secrets.choice(alphabet) for _ in range(8))
    )
    birth_month = MONTH_VALUES[secrets.randbelow(12)]
    birth_day = f"{secrets.randbelow(28) + 1:02d}"
    birth_year = str(1990 + secrets.randbelow(15))
    chosen_gender = gender if gender in VALID_GENDERS else ""
    return AccountData(
        username=username,
        password=password,
        birth_month=birth_month,
        birth_day=birth_day,
        birth_year=birth_year,
        gender=chosen_gender,
    )


def _fill_field(page, selector, value, timeout_ms, field_label, report):
    if not selector or not value:
        return
    locator = page.locator(selector).first
    locator.wait_for(state="visible", timeout=timeout_ms)
    tag = locator.evaluate("el => el.tagName.toLowerCase()")
    if tag == "select":
        try:
            locator.select_option(value=value, timeout=timeout_ms)
        except Exception:
            locator.select_option(label=value, timeout=timeout_ms)
    else:
        locator.fill(value, timeout=timeout_ms)
    report(f"[OK] {field_label} terisi.")


def fill_registration_page(page, config, account, submit=False, status_cb=None):
    """Fill a Playwright page using the configured selectors."""
    report = status_cb or (lambda msg: None)
    clean = validate_config(config)
    selectors = clean["selectors"]
    timeout_ms = clean["timeout_ms"]

    report(f"Membuka {clean['register_url']} ...")
    page.goto(clean["register_url"], wait_until="domcontentloaded", timeout=timeout_ms)

    birth_month = normalize_birth_month(account.birth_month)
    birth_day = normalize_birth_day(account.birth_day)
    birth_year = normalize_birth_year(account.birth_year)

    _fill_field(page, selectors["birthMonth"], birth_month, timeout_ms, "Bulan lahir", report)
    _fill_field(page, selectors["birthDay"], birth_day, timeout_ms, "Tanggal lahir", report)
    _fill_field(page, selectors["birthYear"], birth_year, timeout_ms, "Tahun lahir", report)
    _fill_field(page, selectors["username"], account.username, timeout_ms, "Username", report)
    _fill_field(page, selectors["password"], account.password, timeout_ms, "Password", report)

    if account.gender in ("male", "female"):
        gender_key = "genderMale" if account.gender == "male" else "genderFemale"
        gender_sel = selectors[gender_key]
        if gender_sel:
            locator = page.locator(gender_sel).first
            locator.wait_for(state="visible", timeout=timeout_ms)
            locator.click(timeout=timeout_ms)
            report(f"[OK] Gender ({account.gender}) dipilih.")

    if submit:
        submit_sel = selectors["submit"]
        if not submit_sel:
            raise ValueError("Selector tombol submit kosong.")
        btn = page.locator(submit_sel).first
        btn.wait_for(state="visible", timeout=timeout_ms)
        btn.click(timeout=timeout_ms)
        report("[OK] Tombol submit diklik.")
    else:
        report("Selesai mengisi form (Submit tidak diklik).")


def resolve_launch_options(settings=None, detected=None, use_selected_browser=True):
    """Resolve Playwright Chromium launch kwargs from app browser settings."""
    if not use_selected_browser or settings is None:
        return {}, "Chromium bawaan Playwright"

    detected = detected or {}
    name = getattr(settings, "browser", "")
    custom_path = getattr(settings, "custom_path", "")

    if name in ("Chrome", "Edge", "Brave"):
        path = detected.get(name)
        if path and Path(path).is_file():
            return {"executable_path": path}, f"{name} ({path})"
        return {}, f"Chromium bawaan Playwright ({name} tidak terdeteksi)"

    if name == "Custom":
        if custom_path and Path(custom_path).is_file():
            return {"executable_path": custom_path}, f"Custom ({custom_path})"
        return {}, "Chromium bawaan Playwright (Custom .exe tidak ditemukan)"

    if name == "Windows Default":
        for candidate in ("Chrome", "Edge", "Brave"):
            path = detected.get(candidate)
            if path and Path(path).is_file():
                return {"executable_path": path}, f"{candidate} ({path})"
        return {}, "Chromium bawaan Playwright"

    if name == "Firefox":
        return {}, "Chromium bawaan Playwright (Firefox bawaan sistem tidak didukung launcher Playwright)"

    return {}, "Chromium bawaan Playwright"


def run_autofill(
    config,
    account,
    submit=False,
    headless=False,
    keep_open=True,
    status_cb=None,
    launch_options=None,
    browser_label=None,
):
    """Launch Chromium via Playwright and auto-fill the configured registration form."""
    report = status_cb or (lambda msg: None)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright belum terpasang. Jalankan:\n"
            "  pip install -r requirements.txt\n"
            "  playwright install chromium"
        ) from exc

    opts = {"headless": headless}
    if launch_options:
        opts.update(launch_options)
    report(f"Browser: {browser_label or 'Chromium bawaan Playwright'}")

    with sync_playwright() as p:
        browser = p.chromium.launch(**opts)
        try:
            context = browser.new_context()
            page = context.new_page()
            fill_registration_page(page, config, account, submit=submit, status_cb=report)
            if keep_open and not headless:
                report("Browser dibiarkan terbuka. Tutup jendela browser jika sudah selesai memeriksa.")
                page.wait_for_event("close", timeout=0)
        finally:
            browser.close()

