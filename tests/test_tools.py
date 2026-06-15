import unittest

from agent.core import build_registry
from tools.calculator import calculation_engine


class ToolTests(unittest.TestCase):
    def test_registry_has_required_tool_count(self):
        registry = build_registry()
        self.assertGreaterEqual(len(registry.list_tools()), 10)

    def test_calculation_engine_growth_rate(self):
        result = calculation_engine({"calculation_type": "growth_rate", "inputs": {"old": 100, "new": 125}})
        self.assertTrue(result["ok"])
        self.assertAlmostEqual(result["result"], 0.25)


if __name__ == "__main__":
    unittest.main()

