import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import app
from agent.core import AutonomousResearchAgent
from agent.parser import infer_ticker
from config.settings import get_settings
from tools.sec_edgar import sec_filing_search
from tools.financial_api import fmp_financial_data


class WebTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"VERCEL": "1", "OPENAI_API_KEY": "", "FMP_API_KEY": "", "ALPHA_VANTAGE_API_KEY": "", "RESEARCH_API_TOKEN": ""})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.client = TestClient(app)

    def test_root_and_assets(self):
        self.assertIn("Research with evidence", self.client.get("/").text)
        self.assertEqual(self.client.get("/assets/app.css").status_code, 200)
        self.assertEqual(self.client.get("/assets/app.js").status_code, 200)
        self.assertEqual(self.client.get("/docs").status_code, 200)

    def test_health_without_keys(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["memory"], "request-scoped")
        self.assertFalse(response.json()["live_enabled"])

    def test_demo_with_keys_never_calls_providers_or_writes_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "not-created"
            with patch.dict(os.environ, {"OPENAI_API_KEY": "key", "FMP_API_KEY": "key", "ALPHA_VANTAGE_API_KEY": "key", "VECTOR_DB_PATH": str(target)}), patch("tools.financial_api._get_json", side_effect=AssertionError("network called")) as network:
                first = self.client.post("/api/research", json={"query":"Research BITW", "mode":"demo"})
                second = self.client.post("/api/research", json={"query":"Research BITW"})
                self.assertEqual(first.status_code, 200)
                self.assertEqual(second.status_code, 200)
                self.assertEqual(first.json()["narrative_provider"], "local_fallback")
                self.assertEqual(second.json()["observations"][1 if second.json()["observations"][0]["tool"] == "disambiguation" else 0]["matches"], [])
                self.assertEqual(get_settings().fmp_api_key, "key")
                network.assert_not_called()
                self.assertFalse(target.exists())
                self.assertIn("BITW_2026_Q1_10Q.docx", first.json()["report"])
                self.assertEqual(first.headers["cache-control"], "no-store")

    def test_live_requires_token_and_provider(self):
        payload = {"query":"Research BITW", "mode":"live"}
        self.assertEqual(self.client.post("/api/research", json=payload).status_code, 503)
        with patch.dict(os.environ, {"RESEARCH_API_TOKEN":"secret"}):
            self.assertEqual(self.client.post("/api/research", json=payload).status_code, 401)
            self.assertEqual(self.client.post("/api/research", json=payload, headers={"Authorization":"Bearer wrong"}).status_code, 401)
            self.assertEqual(self.client.post("/api/research", json=payload, headers={"Authorization":"Bearer secret"}).status_code, 503)
            with patch.dict(os.environ, {"FMP_API_KEY":"test-key"}), patch("tools.financial_api._get_json", return_value=[{"symbol":"BITW"}]) as provider:
                result = self.client.post("/api/research", json=payload, headers={"Authorization":"Bearer secret"})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.json()["mode"], "live")
                provider.assert_called()

    def test_invalid_requests(self):
        for payload in [{"query":" "}, {"query":"x"*1001}, {"query":"BITW","mode":"unknown"}]:
            self.assertEqual(self.client.post("/api/research", json=payload).status_code, 422)

    def test_unrecognized_earnings_query_does_not_crash(self):
        self.assertEqual(infer_ticker("How were earnings?"), "")
        self.assertEqual(self.client.post("/api/research", json={"query":"How were earnings?"}).status_code, 200)

    def test_no_unrelated_filing(self):
        self.assertFalse(sec_filing_search({"ticker":"MSFT", "filing_type":"10-K"})["ok"])
        self.assertEqual(sec_filing_search({"ticker":"BITW"})["filings"][0]["filing_type"], "10-Q")

    def test_provider_error_redacted(self):
        with patch.dict(os.environ, {"FMP_API_KEY":"secret-key"}), patch("tools.financial_api._get_json", side_effect=RuntimeError("https://example.com?apikey=secret-key")):
            result = fmp_financial_data({"ticker":"BITW"})
            self.assertFalse(result["ok"])
            self.assertNotIn("secret-key", str(result))

    def test_stateless_agent_isolated(self):
        agent1 = AutonomousResearchAgent(persistent_memory=False)
        agent2 = AutonomousResearchAgent(persistent_memory=False)
        agent1.registry.execute("vector_db_store", {"text":"private evidence"})
        self.assertEqual(agent2.registry.execute("vector_db_search", {"query":"private evidence"})["matches"], [])
