"""Vercel ASGI entrypoint; local dev: uvicorn app:app --reload."""
from __future__ import annotations

import logging
import os
import secrets
from contextlib import nullcontext
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

from agent.core import AutonomousResearchAgent
from config.settings import get_settings, offline_settings

WEB = Path(__file__).resolve().parent / "web"
app = FastAPI(title="Autonomous Financial Research Agent", version="0.2.0")
logger = logging.getLogger(__name__)


class ResearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    mode: Literal["demo", "live"] = "demo"

    @field_validator("query")
    @classmethod
    def nonblank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Enter a research query.")
        return value.strip()


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB / "index.html", headers={
        "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'",
        "X-Content-Type-Options": "nosniff",
    })


@app.get("/assets/app.css", include_in_schema=False)
def stylesheet():
    return FileResponse(WEB / "app.css", media_type="text/css")


@app.get("/assets/app.js", include_in_schema=False)
def script():
    return FileResponse(WEB / "app.js", media_type="application/javascript")


@app.get("/api/health")
def health(response: Response):
    response.headers["Cache-Control"] = "no-store"
    get_settings()
    return {"status": "ok", "memory": "request-scoped", "demo": True, "live_enabled": bool(os.getenv("RESEARCH_API_TOKEN"))}


@app.post("/api/research")
def research(payload: ResearchRequest, response: Response, authorization: Annotated[str | None, Header()] = None):
    response.headers["Cache-Control"] = "no-store"
    if payload.mode == "live":
        # Load local .env when applicable, before reading the access token.
        get_settings()
        token = os.getenv("RESEARCH_API_TOKEN", "")
        if not token:
            raise HTTPException(503, "Live research is not enabled. Configure RESEARCH_API_TOKEN.")
        provided = authorization or ""
        if not secrets.compare_digest(provided.encode(), ("Bearer " + token).encode()):
            raise HTTPException(401, "A valid research access token is required.", headers={"WWW-Authenticate": "Bearer"})
        settings = get_settings()
        if not any((settings.openai_api_key, settings.fmp_api_key, settings.alpha_vantage_api_key)):
            raise HTTPException(503, "No live providers are configured.")
    try:
        with offline_settings() if payload.mode == "demo" else nullcontext():
            result = AutonomousResearchAgent(persistent_memory=False).run(payload.query)
        return {**result, "mode": payload.mode, "memory": "request-scoped"}
    except Exception as exc:
        logger.error("Research request failed (%s)", type(exc).__name__)
        raise HTTPException(500, "Research could not be completed. Try again.") from None
