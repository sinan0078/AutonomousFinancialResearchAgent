import re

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

    for path in sorted(docs_dir.glob("*.docx")):
        name = path.stem.upper()
        if not ticker or name.split("_")[0] != ticker:
            continue
        form = re.search(r"(?:^|_)10-?([KQ])(?:_|$)", name)
        actual = f"10-{form[1]}" if form else "unknown"
        if filing_type and actual.replace("-", "") != filing_type.replace("-", ""):
            continue
        text = _read_docx(path)
        if text.strip():
            matches.append({"source": path.name, "filing_type": actual, "text": text[:20000]})

    result = {"ok": bool(matches), "ticker": ticker, "filings": matches, "source_type": "local_sec_docx"}
    if not matches:
        result["error"] = f"No matching local filing for {ticker} {filing_type}".strip()
    return result
