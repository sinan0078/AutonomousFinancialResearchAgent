from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from config.settings import get_settings


def _tokens(text: str) -> set[str]:
    return {token.lower().strip(".,:;()[]{}") for token in text.split() if len(token) > 3}


@dataclass
class MemoryItem:
    text: str
    metadata: dict[str, Any]


class LocalVectorStore:
    def __init__(self, path: str | None = None) -> None:
        self.path = Path(path or get_settings().vector_db_path)
        self.path.mkdir(parents=True, exist_ok=True)
        self.file = self.path / "memory.jsonl"

    def store(self, text: str, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        item = {"text": text, "metadata": metadata or {}}
        with self.file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        return {"ok": True, "stored": True, "metadata": item["metadata"]}

    def search(self, query: str, limit: int = 5) -> dict[str, Any]:
        if not self.file.exists():
            return {"ok": True, "matches": []}
        query_tokens = _tokens(query)
        scored = []
        for line in self.file.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            score = len(query_tokens & _tokens(item["text"]))
            if score:
                scored.append((score, item))
        scored.sort(key=lambda row: row[0], reverse=True)
        return {"ok": True, "matches": [item for _, item in scored[:limit]]}


def vector_db_store(args: dict[str, Any]) -> dict[str, Any]:
    return LocalVectorStore().store(str(args.get("text", "")), args.get("metadata", {}))


def vector_db_search(args: dict[str, Any]) -> dict[str, Any]:
    return LocalVectorStore().search(str(args.get("query", "")), int(args.get("limit", 5)))



class RequestVectorStore:
    """Ephemeral memory isolated to one agent instance; never touches disk."""

    def __init__(self) -> None:
        self.items: list[dict[str, Any]] = []

    def store(self, args: dict[str, Any]) -> dict[str, Any]:
        item = {"text": str(args.get("text", "")), "metadata": args.get("metadata", {})}
        self.items.append(item)
        return {"ok": True, "stored": True, "metadata": item["metadata"], "persistent": False}

    def search(self, args: dict[str, Any]) -> dict[str, Any]:
        query = _tokens(str(args.get("query", "")))
        scored = [(len(query & _tokens(item["text"])), item) for item in self.items]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return {"ok": True, "matches": [item for score, item in scored if score][:int(args.get("limit", 5))], "persistent": False}
