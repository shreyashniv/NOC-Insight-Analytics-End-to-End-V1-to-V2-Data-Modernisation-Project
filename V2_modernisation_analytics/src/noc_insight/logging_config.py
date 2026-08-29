"""Small structured JSONL logger with safe, version-qualified fields."""

from __future__ import annotations

from datetime import UTC, datetime
import json
from pathlib import Path
from typing import Any


FORBIDDEN_KEY_PARTS = ("password", "secret", "token", "credential", "connection_string", "raw_record")


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class JsonlEventLogger:
    def __init__(self, path: str | Path, *, run_id: str, component: str = "noc-insight") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run_id = run_id
        self.component = component

    def emit(self, event_name: str, *, severity: str = "INFO", status: str = "INFO", **fields: Any) -> None:
        for key in fields:
            lowered = key.lower()
            if any(part in lowered for part in FORBIDDEN_KEY_PARTS):
                raise ValueError(f"Forbidden evidence field: {key}")
        event: dict[str, Any] = {
            "timestamp_utc": utc_now(),
            "severity": severity.upper(),
            "event_name": event_name,
            "service": "noc-insight-analytics",
            "component": self.component,
            "version_boundary": "V2",
            "v2_run_id": self.run_id,
            "status": status.upper(),
        }
        event.update(fields)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(event, sort_keys=True, ensure_ascii=True, default=str) + "\n")

