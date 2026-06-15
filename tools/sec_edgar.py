from __future__ import annotations

from pathlib import Path
from typing import Any

from config.settings import get_settings


def _read_docx(path: Path) -> str:
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("python-docx is required to read SEC .docx filings") from exc
    doc = Document(str(path))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def sec_filing_search(args: dict[str, Any]) -> dict[str, Any]:
    ticker = str(args.get("ticker", "")).upper()
    filing_type = str(args.get("filing_type", "")).upper()
    settings = get_settings()
    docs_dir = Path(settings.sec_docs_path)
    matches: list[dict[str, str]] = []

    if docs_dir.exists() and ticker:
        for path in docs_dir.glob("*.docx") if docs_dir.exists() else []:
            text = _read_docx(path)
            if ticker in path.name.upper() or ticker in text.upper()[:5000]:
                matches.append({"source": str(path), "filing_type": filing_type, "text": text[:20000]})

    if docs_dir.exists() and not matches and filing_type:
        normalized_type = filing_type.replace("-", "")
        for path in docs_dir.glob("*.docx"):
            name = path.name.upper().replace("-", "")
            if normalized_type in name:
                text = _read_docx(path)
                matches.append({"source": str(path), "filing_type": filing_type or "local_docx", "text": text[:20000]})

    return {"ok": True, "ticker": ticker, "filings": matches, "source_type": "local_sec_docx"}
