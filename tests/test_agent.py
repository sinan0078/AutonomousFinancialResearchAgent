import unittest

from agent.core import AutonomousResearchAgent
from config.settings import offline_settings


class AgentTests(unittest.TestCase):
    def test_agent_runs_with_local_fallbacks(self):
        with offline_settings():
            result = AutonomousResearchAgent(persistent_memory=False).run("Create a profile of BITW")
        self.assertIn("report", result)
        self.assertIn("Autonomous Financial Research Report", result["report"])


if __name__ == "__main__":
    unittest.main()
