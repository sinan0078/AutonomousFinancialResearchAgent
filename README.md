# Autonomous Financial Research Agent

An evidence-first financial research prototype by Muhammed Sinan CT. The agent analyzes queries, selects tools, reads bundled SEC filings, obtains financial provider data when configured, synthesizes evidence, and produces a downloadable Markdown report.

## Run locally

Python 3.12 is used for the deployment and local development.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --reload
```

Open http://localhost:8000 for the dashboard or http://localhost:8000/docs for interactive API docs. The offline demo works without any API keys and never calls external providers.

The original CLI is still supported:

```bash
python -m agent.core "Summarize BITW's SEC filing and key risk disclosures."
```

## Deploy to Vercel

1. From the Vercel dashboard, import `sinan0078/AutonomousFinancialResearchAgent` (use this change branch as a preview before merging).
2. Select the **FastAPI** framework preset and repository root. Leave install/build/output settings at their framework defaults; `app.py` is the ASGI entrypoint.
3. Deploy the preview. No provider credentials are required for the offline demo.
4. Verify `/`, `/api/health`, `/docs`, and a demo research request. Confirm the BITW report includes the bundled 10-Q.
5. For optional live research, configure the following variables in Vercel **Settings → Environment Variables**, targeting Preview first, and redeploy. Keep secrets server-side.

| Variable | Purpose |
|---|---|
| `RESEARCH_API_TOKEN` | Required access token for paid/live provider calls. Set a long random secret (e.g. `openssl rand -hex 32`). Live mode is disabled without it. |
| `OPENAI_API_KEY` | Optional narrative generation using OpenAI |
| `FMP_API_KEY` | Optional Financial Modeling Prep profile/financial statements |
| `ALPHA_VANTAGE_API_KEY` | Optional fallback data |
| `AGENT_MODEL` | Optional OpenAI model (default `gpt-4o-mini`) |

Do **not** add these secrets to Git or client-side environment variables. The access token is entered in the dashboard form only to authenticate live calls; it is not saved by the app. For a multi-user production service, replace this shared token with user-level auth, persistent storage and rate limits; configure provider budgets and monitor usage.

### API smoke test

```bash
curl -fsS https://YOUR-PREVIEW.vercel.app/api/health
curl -fsS https://YOUR-PREVIEW.vercel.app/api/research \
    -H 'Content-Type: application/json' \
    -d '{"query":"Summarize BITW SEC filing","mode":"demo"}'
```

For live mode, use `"mode":"live"` and send an `Authorization: Bearer YOUR_RESEARCH_API_TOKEN` header. Live mode requires at least one configured provider, and missing provider data is surfaced as limitations instead of fabricated results.

## Architecture and Vercel constraints

```
Browser / API client
        │
FastAPI entrypoint (app.py)
        │
Request-scoped research agent
        ├── Tool registry → SEC documents / FMP / Alpha Vantage
        ├── In-memory vector and episodic memory (request-local)
        └── Synthesis → OpenAI or deterministic fallback
        │
JSON response + Markdown report
```

- Runtime files (browser assets and SEC documents) are explicitly bundled. The deployed app never writes to the read-only project filesystem.
- Each web request gets a separate agent and memory instance. The CLI retains its original file-backed memory behavior; no durable cross-request memory is claimed.
- The function uses a 300-second maximum duration with Fluid Compute. Financial API requests use bounded reads and timeouts; OpenAI uses a 30-second timeout with no automatic retries.
- The web dashboard uses standard HTML/CSS/JS and same-origin API routes, so no additional frontend build or CORS configuration is needed.
- All results are evidence-limited, for education/research only, not financial advice.

## Data sources and limitations

The demo reads historical bundled filings:

- `data/sec_filings/BITW_2026_Q1_10Q.docx`
- `data/sec_filings/SECTOR10_10K.docx`

Live SEC EDGAR retrieval, live web/news search, and automatic earnings-period discovery are **not implemented** in this prototype. News sentiment is a simple text-based heuristic, not sentiment measured from actual live news. Live market-provider availability and entitlements vary; verify with actual credentials before promoting a deployment. The project does not make investment predictions or place trades.

## Verify

```bash
python -m pip install 'httpx>=0.28,<1'
python -m unittest discover tests -v
python -m compileall -q app.py agent config memory synthesis tools
```

Tests exercise the original agent, memory, tools and synthesis plus health, static assets, demo isolation, authentication, input validation, and mocked upstream provider calls. A live Vercel preview build and real provider integration require separate verification.

## AI Assistance Disclosure

AI assistance was used to scaffold and implement the initial project structure, agent orchestration, API wrappers, memory abstractions, synthesis logic, tests, documentation and Vercel deployment adapter. Review the changes and validate provider responses before final deployment.
