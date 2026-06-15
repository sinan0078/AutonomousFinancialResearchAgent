import unittest

from agent.core import AutonomousResearchAgent


class AgentTests(unittest.TestCase):
    def test_agent_runs_with_local_fallbacks(self):
        result = AutonomousResearchAgent().run("Create a profile of BITW")
        self.assertIn("report", result)
        self.assertIn("Autonomous Financial Research Report", result["report"])


if __name__ == "__main__":
    unittest.main()

