"""Local, anonymous participant-readiness tracker (no account credentials)."""
import copy
import csv
import json
import os
import secrets
import tempfile
from pathlib import Path

MAX_CLASSES = 100
MAX_PARTICIPANTS = 500
STATUSES = ("pending", "ready", "blocked")


def new_roster():
    return {"version": 1, "classes": []}


def validate(data):
    if not isinstance(data, dict) or set(data) != {"version", "classes"} or type(data["version"]) is not int or data["version"] != 1:
        raise ValueError("Format daftar kelas tidak valid.")
    classes = data["classes"]
    if not isinstance(classes, list) or len(classes) > MAX_CLASSES:
        raise ValueError("Daftar kelas tidak valid.")
    names = set()
    for item in classes:
        if not isinstance(item, dict) or set(item) != {"name", "participants"}:
            raise ValueError("Format kelas tidak valid.")
        name = item["name"]
        if not isinstance(name, str) or not 1 <= len(name) <= 60 or name != name.strip() or not name.isprintable():
            raise ValueError("Nama kelas harus 1–60 karakter.")
        if name.casefold() in names:
            raise ValueError("Nama kelas duplikat.")
        names.add(name.casefold())
        participants = item["participants"]
        if not isinstance(participants, list) or not 1 <= len(participants) <= MAX_PARTICIPANTS:
            raise ValueError("Jumlah peserta tidak valid.")
        if any(status not in STATUSES for status in participants):
            raise ValueError("Status peserta tidak valid.")
    return data


def add_class(data, name, count):
    if not isinstance(name, str) or type(count) is not int or not 1 <= count <= MAX_PARTICIPANTS:
        raise ValueError("Jumlah peserta harus 1–500.")
    candidate = copy.deepcopy(data)
    candidate["classes"].append({"name": name.strip(), "participants": ["pending"] * count})
    return validate(candidate)


def set_status(data, class_index, number, status):
    if type(class_index) is not int or not 0 <= class_index < len(data["classes"]):
        raise ValueError("Kelas tidak ditemukan.")
    if type(number) is not int or not 1 <= number <= len(data["classes"][class_index]["participants"]):
        raise ValueError("Peserta tidak ditemukan.")
    if status not in STATUSES:
        raise ValueError("Status tidak valid.")
    candidate = copy.deepcopy(data)
    candidate["classes"][class_index]["participants"][number - 1] = status
    return validate(candidate)


def counts(item):
    return {status: item["participants"].count(status) for status in STATUSES}


def next_pending(item, after=0):
    people = item["participants"]
    return next((i for i in range(after + 1, len(people) + 1) if people[i - 1] == "pending"),
                next((i for i, s in enumerate(people, 1) if s == "pending"), None))


def suggest_username():
    """One ephemeral pseudonym for the selected participant, not an availability check."""
    return secrets.choice(("Orbit", "Nova", "Pixel", "Comet", "Cloud", "Lunar")) + str(secrets.randbelow(900000) + 100000)


def load_roster(path):
    path = Path(path)
    if not path.exists():
        return new_roster()
    with path.open(encoding="utf-8") as handle:
        return validate(json.load(handle))


def save_roster(data, path):
    validate(data)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".roster-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def export_csv(data, path):
    validate(data)
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("class", "participant_number", "status", "source"))
        for item in data["classes"]:
            name = item["name"]
            # Prevent spreadsheet formula injection from administrator-supplied labels.
            if name.lstrip().startswith(("=", "+", "-", "@")):
                name = "'" + name
            for number, status in enumerate(item["participants"], 1):
                writer.writerow((name, number, status, "manual_user_attestation"))
