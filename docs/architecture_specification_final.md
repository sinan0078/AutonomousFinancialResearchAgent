# Architecture Specification

## Objective

ARA-1 is an autonomous financial research agent that receives a natural-language research query, plans the research workflow, calls data tools, synthesizes findings, resolves conflicts, and produces a professional markdown investment research report.

## Agent Pattern

The first implementation uses Plan-and-Execute. This is easier to audit than pure ReAct and aligns well with the assignment requirement for transparent traces.

## Cognitive Loop

1. Query analysis and ambiguity detection.
2. Ticker/entity inference.
3. Research plan generation.
4. Tool execution through a registry.
5. Fallback execution if a primary tool fails.
6. Observation logging to episodic memory.
7. Synthesis using source reliability rules.
8. Report generation.
9. Long-term memory storage.

## Tool Registry

The registry contains more than 10 tools:

- company_profile
- financial_data_api
- alpha_vantage_data
- sec_filing_search
- web_search
- news_sentiment
- earnings_transcript
- peer_comparison
- calculation_engine
- fact_checker
- report_generator
- vector_db_search
- vector_db_store

## Memory

- Short-term: in-process observations for the current run.
- Long-term: local JSONL semantic memory abstraction; can be replaced with Chroma.
- Episodic: JSONL logs of tool calls, strategies, and failures.

## Synthesis

The synthesis layer prioritizes SEC filings first, then financial APIs, earnings transcripts, major news, web sources, and finally social/unverified sources.

## Error Handling

Fallbacks are registered in `agent/fallback_chains.py`. The implementation also includes retry and circuit-breaker primitives for API hardening.

