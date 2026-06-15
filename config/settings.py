from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_dotenv(path: str = ".env") -> None:
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    fmp_api_key: str = os.getenv("FMP_API_KEY", "")
    alpha_vantage_api_key: str = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    agent_model: str = os.getenv("AGENT_MODEL", "gpt-4o-mini")
    sec_docs_path: str = os.getenv("SEC_DOCS_PATH", "data/sec_filings")
    vector_db_path: str = os.getenv("VECTOR_DB_PATH", ".vector_store")


def get_settings() -> Settings:
    load_dotenv()
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        fmp_api_key=os.getenv("FMP_API_KEY", ""),
        alpha_vantage_api_key=os.getenv("ALPHA_VANTAGE_API_KEY", ""),
        agent_model=os.getenv("AGENT_MODEL", "gpt-4o-mini"),
        sec_docs_path=os.getenv("SEC_DOCS_PATH", "data/sec_filings"),
        vector_db_path=os.getenv("VECTOR_DB_PATH", ".vector_store"),
    )

