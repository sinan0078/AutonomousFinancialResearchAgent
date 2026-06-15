from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def report_generator(args: dict[str, Any]) -> dict[str, Any]:
    title = args.get("title", "Investment Research Report")
    sections = args.get("sections", {}) or {}
    sources = args.get("sources", []) or []
    lines = [f"# {title}", "", f"Generated: {datetime.now(timezone.utc).isoformat()}", ""]
    for name, content in sections.items():
        lines.extend([f"## {name}", "", str(content).strip(), ""])
    lines.extend(["## Sources", ""])
    for idx, source in enumerate(sources, 1):
        lines.append(f"{idx}. {source}")
    return {"ok": True, "report_markdown": "\n".join(lines)}

