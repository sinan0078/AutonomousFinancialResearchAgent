# Autonomous Financial Research Agent

Project 1A submission scaffold for Muhammed Sinan.

This repository builds an autonomous financial research agent for US stocks and crypto ETFs such as BITW. The agent uses OpenAI for reasoning when available, local deterministic fallbacks when API access is unavailable, a local vector-memory abstraction, SEC document ingestion, FMP as the primary financial data API, and Alpha Vantage as a fallback.

## Research dashboard

From the repository root in a Python 3.11 virtual environment:

```bash
python -m pip install -r requirements-dashboard.txt
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

Run the default BITW question offline. Use explicit symbols such as $IBM for unfamiliar issuers. Queries support up to four symbols. Try "Compare Microsoft and Apple" with provider keys or "$NVDA earnings Q1 2025" with FMP transcript access. Run the dashboard tests with `python -m unittest discover tests`.

Reports and query traces persist locally. Keep .env and .vector_store private. Configuring OpenAI sends the question and excerpts to that service. Check the [submission review](REVIEW.md) before use.

## Quick Start

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and add your keys:

```env
OPENAI_API_KEY=...
FMP_API_KEY=...
ALPHA_VANTAGE_API_KEY=...
```

4. Run a sample research query:

```bash
python -m agent.core "Create a comprehensive profile of Microsoft Corporation."
```

5. Run tests:

```bash
python -m unittest discover tests
```

## Architecture

The agent follows a Plan-and-Execute pattern:

1. Analyze the query.
2. Create a research plan.
3. Select tools from the registry.
4. Execute tools with input validation and a profile fallback.
5. Store important observations in memory.
6. Summarize selected fields and local filing excerpts with numbered sources.
7. Generate a cited markdown report.

## Included SEC Data

The repository includes locally copied SEC filing documents:

- `data/sec_filings/BITW_2026_Q1_10Q.docx`
- `data/sec_filings/SECTOR10_10K.docx`

These are used by the local SEC document ingestion tool. Live SEC EDGAR retrieval can be added later through the same `sec_filing_search` interface.

## AI Assistance Disclosure

AI assistance was used to scaffold and implement the initial project structure, agent orchestration, API wrappers, memory abstractions, synthesis logic, tests, and documentation. All generated code should be reviewed and validated before final submission.

