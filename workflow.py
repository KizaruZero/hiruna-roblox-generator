"""Local, single-account acceptance test state. No network or secrets."""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import tempfile

STEPS = ("registered", "relogin", "played")
VALID = ("pending", "passed", "blocked")

@dataclass
class Result:
    status: str = "pending"
    recorded_at: str = ""

@dataclass
class Workflow:
    registered: Result
    relogin: Result
    played: Result

    @classmethod
    def new(cls):
        return cls(*(Result() for _ in STEPS))

    def get(self, step):
        if step not in STEPS:
            raise ValueError("Unknown checkpoint")
        return getattr(self, step)

    def available(self, step):
        if step not in STEPS:
            raise ValueError("Unknown checkpoint")
        return all(self.get(s).status == "passed" for s in STEPS[:STEPS.index(step)])

    def record(self, step, status):
        if not self.available(step):
            raise ValueError("Complete preceding checkpoints first")
        if status not in VALID:
            raise ValueError("Invalid status")
        setattr(self, step, Result(status, datetime.now(timezone.utc).isoformat() if status != "pending" else ""))
        for later in STEPS[STEPS.index(step)+1:]:
            setattr(self, later, Result())

    @property
    def complete(self):
        return all(self.get(s).status == "passed" for s in STEPS)

    def to_dict(self):
        return {"version": 1, "source": "manual_user_attestation", **asdict(self)}

    @classmethod
    def from_dict(cls, data):
        if data.get("version") != 1 or data.get("source") != "manual_user_attestation":
            raise ValueError("Unsupported state")
        state = cls.new()
        for step in STEPS:
            item = data.get(step)
            if not isinstance(item, dict) or item.get("status") not in VALID:
                raise ValueError("Invalid checkpoint data")
            status = item["status"]
            timestamp = item.get("recorded_at", "")
            if not isinstance(timestamp, str) or (status == "pending" and timestamp) or (status != "pending" and not timestamp):
                raise ValueError("Invalid timestamp")
            if timestamp:
                parsed = datetime.fromisoformat(timestamp)
                if parsed.tzinfo is None:
                    raise ValueError("Timezone required")
            if status != "pending" and not state.available(step):
                raise ValueError("Checkpoint order invalid")
            setattr(state, step, Result(status, timestamp))
        return state

def save(state, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".state-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state.to_dict(), handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def load(path):
    path = Path(path)
    if not path.exists():
        return Workflow.new()
    with path.open(encoding="utf-8") as handle:
        return Workflow.from_dict(json.load(handle))
