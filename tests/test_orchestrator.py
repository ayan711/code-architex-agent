from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from cloud_dev_agent.services.interpreter import RuleBasedRequirementInterpreter
from cloud_dev_agent.services.orchestrator import CloudDevAgent


class OrchestratorTests(unittest.TestCase):
    def test_execution_trace_captures_pipeline_roles(self) -> None:
        with TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            agent = CloudDevAgent(
                repo_root=repo_root,
                interpreter=RuleBasedRequirementInterpreter(),
            )

            result = agent.run(
                prompt="Build a Python CLI that summarizes invoices.",
                repo_name="invoice-agent",
                specs_dir="specs",
                generated_dir="generated",
            )

            self.assertEqual(result.requirement_source, "rule_based")
            self.assertEqual(len(result.execution_trace), 7)
            self.assertEqual(result.execution_trace[0].role, "requirement_analyst")
            self.assertEqual(result.execution_trace[1].role, "spec_author")
            self.assertEqual(result.execution_trace[2].role, "planner")
            self.assertEqual(result.execution_trace[3].role, "delivery")
            self.assertEqual(result.execution_trace[4].role, "generator")
            self.assertEqual(result.execution_trace[5].role, "validator")
            self.assertEqual(result.execution_trace[6].role, "delivery")


if __name__ == "__main__":
    unittest.main()
