from __future__ import annotations

from pathlib import Path
from typing import Any

from config.settings import get_settings


def _read_docx(path: Path) -> str:
    from docx import Document

    doc = Document(str(path))
    return "\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())


def sec_filing_search(args: dict[str, Any]) -> dict[str, Any]:
    ticker = str(args.get("ticker", "")).upper()
    filing_type = str(args.get("filing_type", "")).upper().replace("-", "")
    docs_dir = Path(get_settings().sec_docs_path)
    matches: list[dict[str, str]] = []

    # Only match identified bundled companies. Never substitute another issuer's filing.
    aliases = {"SECI": "SECTOR10"}
    prefix = aliases.get(ticker, ticker)
    if ticker and docs_dir.is_dir():
        for path in sorted(docs_dir.glob("*.docx")):
            name = path.stem.upper()
            if not name.startswith(prefix + "_"):
                continue
            actual_type = "10-Q" if "10Q" in name else "10-K" if "10K" in name else "unknown"
            if filing_type and actual_type.replace("-", "") != filing_type:
                continue
            matches.append({"source": path.name, "filing_type": actual_type, "text": _read_docx(path)[:20000]})

    return {"ok": bool(matches), "ticker": ticker, "filings": matches, "source_type": "local_sec_docx",
            **({} if matches else {"error": "No matching bundled SEC filing; live SEC retrieval is not implemented."})}
