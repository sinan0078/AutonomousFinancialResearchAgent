from __future__ import annotations

from typing import Any


def web_search(args: dict[str, Any]) -> dict[str, Any]:
    query = str(args.get("query", ""))
    return {
        "ok": True,
        "query": query,
        "results": [
            {
                "title": f"Manual web research required: {query}",
                "url": "",
                "snippet": "No web search API is configured in this prototype. Add Tavily, SerpAPI, Brave Search, or another provider.",
            }
        ],
    }

