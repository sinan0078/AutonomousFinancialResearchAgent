from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config.settings import get_settings


class EpisodicMemory:
    def __init__(self, path: str | Path | None = None, *, persistent: bool = True) -> None:
        self.path = Path(path or Path(get_settings().vector_db_path) / "episodes.jsonl") if persistent else None
        self.records: list[dict[str, Any]] = []
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, event_type: str, payload: dict[str, Any]) -> None:
        record = {"time": datetime.now(timezone.utc).isoformat(), "event_type": event_type, "payload": payload}
        if self.path is None:
            self.records.append(record)
        else:
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
