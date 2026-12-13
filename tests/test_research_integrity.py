import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agent.core import AutonomousResearchAgent
from agent.parser import symbols
from tools.sec_edgar import sec_filing_search
from tools.financial_api import _response
from tools.company_profile import company_profile


class ResearchIntegrity(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        env = patch.dict(os.environ, SEC_DOCS_PATH=folder.name, VECTOR_DB_PATH=folder.name,
                         OPENAI_API_KEY="", FMP_API_KEY="", ALPHA_VANTAGE_API_KEY="")
        env.start()
        self.addCleanup(env.stop)

    def test_symbols(self):
        self.assertEqual(symbols("Compare $IBM and Apple"), ["IBM", "AAPL"])
        self.assertEqual(symbols("Show me earnings"), [])
        self.assertEqual(symbols("BITW 10-Q risk"), ["BITW"])

    @patch("tools.sec_edgar._read_docx", return_value="Risk factors")
    def test_issuer_and_form(self, read):
        (self.root / "BITW_2026_Q1_10Q.docx").touch()
        self.assertFalse(sec_filing_search({"ticker": "MSFT", "filing_type": "10-Q"})["ok"])
        self.assertFalse(sec_filing_search({"ticker": "BITW", "filing_type": "10-K"})["ok"])
        read.assert_not_called()
        result = sec_filing_search({"ticker": "BITW"})
        self.assertEqual(result["filings"][0]["filing_type"], "10-Q")

    def test_provider_errors(self):
        for payload in [[], {"Note": "limit"}, [{"symbol": "MSFT"}]]:
            with patch("tools.financial_api._get_json", return_value=payload):
                self.assertFalse(_response("fmp", "IBM", "unused")["ok"])

    @patch.dict(os.environ, ALPHA_VANTAGE_API_KEY="test")
    @patch("tools.financial_api._get_json", return_value={"Symbol": "IBM", "Name": "IBM"})
    def test_profile_fallback(self, request):
        self.assertEqual(company_profile({"ticker": "IBM"})["provider"], "alpha_vantage")
        request.assert_called_once()

    @patch("agent.core.generate_with_openai_or_local")
    def test_no_evidence(self, generate):
        result = AutonomousResearchAgent().run("earnings news")
        self.assertFalse(result["sources"])
        self.assertIn("Insufficient evidence", result["report"])
        generate.assert_not_called()

    def test_dashboard(self):
        try:
            from streamlit.testing.v1 import AppTest
        except ImportError:
            self.skipTest("Install requirements-dashboard.txt")
        from docx import Document
        doc = Document()
        doc.add_paragraph("Risk factors include volatility.")
        doc.save(self.root / "BITW_10Q.docx")
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "dashboard.py"), default_timeout=30).run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "1")
        self.assertIn("volatility", app.session_state["result"]["report"])
