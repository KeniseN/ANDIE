# backend/telemetry.py
import json
from pathlib import Path
from backend.schemas import TurnTelemetryRecord


class TelemetryLogger:
    def __init__(self, log_path: str = "logs/turns.jsonl") -> None:
        self.path = Path(log_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log_turn(self, record: TurnTelemetryRecord) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(record.model_dump_json() + "\n")

    def read_session(self, session_id: str) -> list[dict]:
        if not self.path.exists():
            return []
        rows = []
        with self.path.open("r", encoding="utf-8") as f:
            for line in f:
                item = json.loads(line)
                if item.get("session_id") == session_id:
                    rows.append(item)
        return rows