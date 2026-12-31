from __future__ import annotations

import sys
from typing import Any

from agent.disambiguation import documented_assumption
from agent.fallback_chains import FALLBACK_CHAINS
from agent.parser import infer_ticker
from agent.query_analyzer import analyze_query
from memory.episodic import EpisodicMemory
from memory.vector_store import RequestVectorStore, vector_db_search, vector_db_store
from synthesis.engine import SynthesisEngine
from tools.calculator import calculation_engine
from tools.company_profile import company_profile
from tools.earnings import earnings_transcript
from tools.fact_checker import fact_checker
from tools.financial_api import alpha_vantage_data, fmp_financial_data
from tools.llm_client import generate_with_openai_or_local
from tools.news_sentiment import news_sentiment
from tools.peer_comparison import peer_comparison
from tools.report_gen import report_generator
from tools.sec_edgar import sec_filing_search
from tools.tool_registry import ToolDefinition, ToolRegistry
from tools.web_search import web_search


def build_registry(*, persistent_memory: bool = True) -> ToolRegistry:
    registry = ToolRegistry()
    memory = None if persistent_memory else RequestVectorStore()
    schemas = {
        "ticker": {"required": ["ticker"]},
        "query": {"required": ["query"]},
        "none": {"required": []},
        "calc": {"required": ["calculation_type", "inputs"]},
        "claim": {"required": ["claim"]},
        "report": {"required": ["sections"]},
        "memory_store": {"required": ["text"]},
    }
    registry.register(ToolDefinition("company_profile", "Fetch company profile data.", schemas["ticker"], company_profile, FALLBACK_CHAINS.get("company_profile", [])))
    registry.register(ToolDefinition("financial_data_api", "Fetch primary financial data from FMP.", schemas["ticker"], fmp_financial_data, FALLBACK_CHAINS.get("financial_data_api", [])))
    registry.register(ToolDefinition("alpha_vantage_data", "Fallback financial data from Alpha Vantage.", schemas["ticker"], alpha_vantage_data))
    registry.register(ToolDefinition("sec_filing_search", "Search local SEC filing documents.", schemas["ticker"], sec_filing_search, FALLBACK_CHAINS.get("sec_filing_search", [])))
    registry.register(ToolDefinition("web_search", "Search web/news sources.", schemas["query"], web_search))
    registry.register(ToolDefinition("news_sentiment", "Score sentiment of news text.", schemas["none"], news_sentiment))
    registry.register(ToolDefinition("earnings_transcript", "Retrieve earnings call transcript.", schemas["ticker"], earnings_transcript, FALLBACK_CHAINS.get("earnings_transcript", [])))
    registry.register(ToolDefinition("peer_comparison", "Compare peers.", schemas["ticker"], peer_comparison))
    registry.register(ToolDefinition("calculation_engine", "Run financial calculations.", schemas["calc"], calculation_engine))
    registry.register(ToolDefinition("fact_checker", "Verify a claim against supplied sources.", schemas["claim"], fact_checker))
    registry.register(ToolDefinition("report_generator", "Generate markdown research report.", schemas["report"], report_generator))
    registry.register(ToolDefinition("vector_db_search", "Search long-term local memory.", schemas["query"], vector_db_search if memory is None else memory.search))
    registry.register(ToolDefinition("vector_db_store", "Store text in long-term local memory.", schemas["memory_store"], vector_db_store if memory is None else memory.store))
    return registry


class AutonomousResearchAgent:
    def __init__(self, *, persistent_memory: bool = True) -> None:
        self.registry = build_registry(persistent_memory=persistent_memory)
        self.synthesis = SynthesisEngine()
        self.episodes = EpisodicMemory(persistent=persistent_memory)

    def plan(self, query: str) -> list[tuple[str, dict[str, Any]]]:
        analysis = analyze_query(query)
        ticker = infer_ticker(query)
        plan: list[tuple[str, dict[str, Any]]] = [("vector_db_search", {"query": query})]
        if analysis["requires_disambiguation"]:
            plan.append(("web_search", {"query": query}))
        if ticker:
            plan.extend([
                ("company_profile", {"ticker": ticker}),
                ("financial_data_api", {"ticker": ticker, "function": "INCOME_STATEMENT"}),
                ("sec_filing_search", {"ticker": ticker}),
            ])
        if ticker and "earnings" in query.lower():
            plan.append(("earnings_transcript", {"ticker": ticker}))
        if ticker and "compare" in query.lower():
            plan.append(("peer_comparison", {"ticker": ticker, "peers": ["AMZN", "GOOGL"]}))
        plan.append(("news_sentiment", {"query": query}))
        return plan

    def run(self, query: str) -> dict[str, Any]:
        analysis = analyze_query(query)
        observations = []
        if analysis["requires_disambiguation"]:
            observations.append({"ok": True, "tool": "disambiguation", "assumption": documented_assumption(query)})

        for tool_name, args in self.plan(query):
            result = self.registry.execute(tool_name, args)
            observations.append(result)
            self.episodes.log("tool_call", {"tool": tool_name, "args": args, "ok": result.get("ok")})

        synthesized = self.synthesis.synthesize(query, observations)
        evidence = self._evidence_brief(observations)
        narrative = generate_with_openai_or_local(
            "Create a concise investment research narrative from this query and evidence.\n\n"
            f"Query: {query}\n\nEvidence:\n{evidence}"
        )
        sections = {
            "Executive Summary": narrative["text"],
            "Tool Trace": synthesized["summary"],
            "Evidence Collected": evidence or "No evidence collected.",
            "Research Basis": f"Query analyzed as {analysis}.",
            "Limitations": "\n".join([*synthesized["limitations"], "Local SEC documents are historical snapshots; web search and news sentiment are prototype tools, not live news feeds. Research output is not investment advice.", f"Narrative provider: {narrative['provider']}."]),
        }
        report = self.registry.execute("report_generator", {
            "title": "Autonomous Financial Research Report",
            "sections": sections,
            "sources": [str(obs.get("source") or obs.get("tool")) for obs in observations],
        })
        self.registry.execute("vector_db_store", {"text": report.get("report_markdown", ""), "metadata": {"query": query}})
        return {"query": query, "analysis": analysis, "observations": observations, "report": report.get("report_markdown", ""), "narrative_provider": narrative["provider"]}

    @staticmethod
    def _evidence_brief(observations: list[dict[str, Any]]) -> str:
        lines: list[str] = []
        for obs in observations:
            if obs.get("assumption"):
                lines.append(f"Disambiguation: {obs['assumption']}")
            if obs.get("filings"):
                for filing in obs["filings"][:2]:
                    text = str(filing.get("text", "")).replace("\n", " ")
                    lines.append(f"SEC filing {filing.get('source')} ({filing.get('filing_type')}): {text[:1200]}")
            data = obs.get("data")
            if data:
                lines.append(f"{obs.get('provider', obs.get('tool'))} data preview: {str(data)[:1200]}")
            if obs.get("sentiment"):
                lines.append(f"Query-text sentiment (not market news): {obs['sentiment']} with score {obs.get('score')}")
        return "\n\n".join(lines)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    query = " ".join(sys.argv[1:]) or "Create a comprehensive profile of Microsoft Corporation."
    result = AutonomousResearchAgent().run(query)
    print(result["report"])


if __name__ == "__main__":
    main()
