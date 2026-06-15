# Agent Trace Gallery

## Trace 1: BITW Profile

The agent infers ticker `BITW`, searches memory, fetches profile data if API keys are present, reads local SEC filings, scores query sentiment, and generates a markdown report.

## Trace 2: Ambiguous Banks Query

The agent classifies the query as high ambiguity and records an explicit assumption before proceeding.

## Trace 3: API Failure

If FMP is unavailable, the company profile and financial data tools fall back to Alpha Vantage when a key is configured.

