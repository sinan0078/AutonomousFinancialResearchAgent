from __future__ import annotations

import os
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, replace
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = ""
    fmp_api_key: str = ""
    alpha_vantage_api_key: str = ""
    agent_model: str = "gpt-4o-mini"
    sec_docs_path: str = str(ROOT / "data/sec_filings")
    vector_db_path: str = ".vector_store"


_override: ContextVar[Settings | None] = ContextVar("settings_override", default=None)


def get_settings() -> Settings:
    override = _override.get()
    if override is not None:
        return override
    # Vercel injects environment variables; never depend on bundled .env files.
    if not os.getenv("VERCEL"):
        load_dotenv(ROOT / ".env", override=False)
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        fmp_api_key=os.getenv("FMP_API_KEY", ""),
        alpha_vantage_api_key=os.getenv("ALPHA_VANTAGE_API_KEY", ""),
        agent_model=os.getenv("AGENT_MODEL", "gpt-4o-mini"),
        sec_docs_path=os.getenv("SEC_DOCS_PATH", str(ROOT / "data/sec_filings")),
        vector_db_path=os.getenv("VECTOR_DB_PATH", ".vector_store"),
    )


@contextmanager
def offline_settings():
    """Disable external providers for this request only, even when keys are set."""
    token = _override.set(replace(get_settings(), openai_api_key="", fmp_api_key="", alpha_vantage_api_key=""))
    try:
        yield
    finally:
        _override.reset(token)
