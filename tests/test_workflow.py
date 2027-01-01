import json
from pathlib import Path
import tempfile
import unittest
from workflow import Workflow, load, save

class WorkflowTests(unittest.TestCase):
    def test_initial(self):
        s = Workflow.new()
        self.assertTrue(s.available("registered"))
        self.assertFalse(s.available("relogin"))
        self.assertFalse(s.complete)

    def test_out_of_order(self):
        with self.assertRaises(ValueError):
            Workflow.new().record("played", "passed")

    def test_blocked(self):
        s = Workflow.new()
        s.record("registered", "blocked")
        self.assertFalse(s.available("relogin"))
        self.assertFalse(s.complete)

    def test_complete(self):
        s = Workflow.new()
        for step in ("registered", "relogin", "played"):
            s.record(step, "passed")
        self.assertTrue(s.complete)
        s.record("registered", "blocked")
        self.assertFalse(s.complete)
        self.assertEqual(s.relogin.status, "pending")
        self.assertEqual(s.played.status, "pending")

    def test_persistence(self):
        s = Workflow.new()
        s.record("registered", "passed")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "result.json"
            self.assertFalse(load(path).complete)
            save(s, path)
            self.assertEqual(load(path).to_dict(), s.to_dict())
            self.assertEqual(json.loads(path.read_text())["source"], "manual_user_attestation")

    def test_reject_corrupt_order(self):
        data = Workflow.new().to_dict()
        data["played"] = {"status":"passed", "recorded_at":"2027-01-01T00:00:00+00:00"}
        with self.assertRaises(ValueError):
            Workflow.from_dict(data)

if __name__ == "__main__":
    unittest.main()
