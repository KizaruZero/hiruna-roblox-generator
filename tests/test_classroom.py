import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from classroom import (add_class, counts, export_csv, load_roster, new_roster,
                       next_pending, save_roster, set_status, suggest_username, validate)


class ClassroomTests(unittest.TestCase):
    def setUp(self):
        self.data = add_class(new_roster(), "Kelas A", 3)

    def test_multiple_classes_and_counts(self):
        result = add_class(self.data, "Kelas B", 28)
        self.assertEqual(len(result["classes"]), 2)
        self.assertEqual(len(self.data["classes"]), 1)
        self.assertEqual(counts(result["classes"][1]), {"pending": 28, "ready": 0, "blocked": 0})

    def test_invalid_inputs(self):
        for name, count in [("", 1), ("A", 0), ("A", 501), ("A", True), ("kelas a", 1), ("a\nb", 2)]:
            with self.subTest(name=name, count=count), self.assertRaises(ValueError):
                add_class(self.data, name, count)

    def test_boundaries(self):
        self.assertEqual(len(add_class(new_roster(), "Min", 1)["classes"][0]["participants"]), 1)
        self.assertEqual(len(add_class(new_roster(), "Max", 500)["classes"][0]["participants"]), 500)

    def test_manual_status_and_next(self):
        updated = set_status(self.data, 0, 1, "ready")
        updated = set_status(updated, 0, 2, "blocked")
        self.assertEqual(counts(updated["classes"][0]), {"pending": 1, "ready": 1, "blocked": 1})
        self.assertEqual(next_pending(updated["classes"][0], 1), 3)
        self.assertEqual(next_pending(updated["classes"][0], 3), 3)
        self.assertIsNone(next_pending(set_status(updated, 0, 3, "ready")["classes"][0]))
        self.assertEqual(self.data["classes"][0]["participants"], ["pending"] * 3)

    def test_invalid_status_and_index(self):
        for idx, num, status in [(-1, 1, "ready"), (0, 0, "ready"), (0, 4, "ready"), (0, 1, "fake")]:
            with self.assertRaises(ValueError):
                set_status(self.data, idx, num, status)

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "roster.json"
            self.assertEqual(load_roster(path), new_roster())
            updated = set_status(self.data, 0, 2, "ready")
            save_roster(updated, path)
            self.assertEqual(load_roster(path), updated)
            self.assertEqual(list(Path(tmp).iterdir()), [path])

    def test_corrupt_state_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "roster.json"
            path.write_text('{"version": 1, "classes": [null]}')
            previous = path.read_bytes()
            with self.assertRaises(ValueError):
                load_roster(path)
            self.assertEqual(path.read_bytes(), previous)

    def test_failed_save_preserves_previous(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "roster.json"
            save_roster(self.data, path)
            with patch("classroom.os.replace", side_effect=OSError("failed")):
                with self.assertRaises(OSError):
                    save_roster(set_status(self.data, 0, 1, "ready"), path)
            self.assertEqual(load_roster(path), self.data)
            self.assertEqual(list(Path(tmp).iterdir()), [path])

    def test_schema_rejects_credentials_and_invalid_status(self):
        for key, value in [("password", "secret"), ("username", "account"), ("participants", ["unknown"])]:
            candidate = json.loads(json.dumps(self.data))
            candidate["classes"][0][key] = value
            with self.assertRaises(ValueError):
                validate(candidate)

    def test_csv_formula_safety(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.csv"
            export_csv(add_class(self.data, "=1+1", 1), path)
            with path.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            self.assertEqual(rows[0], ["class", "participant_number", "status", "source"])
            self.assertEqual(rows[-1], ["'=1+1", "1", "pending", "manual_user_attestation"])

    def test_suggestion_is_ephemeral(self):
        before = json.dumps(self.data)
        self.assertRegex(suggest_username(), r"^(Orbit|Nova|Pixel|Comet|Cloud|Lunar)[0-9]{6}$")
        self.assertEqual(json.dumps(self.data), before)


if __name__ == "__main__":
    unittest.main()
