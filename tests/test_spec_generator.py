from __future__ import annotations

import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from cloud_dev_agent.services.interpreter import RuleBasedRequirementInterpreter
from cloud_dev_agent.services.spec_generator import SpecGenerator


class SpecGeneratorTests(unittest.TestCase):
    def test_builds_and_writes_markdown_spec(self) -> None:
        interpreter = RuleBasedRequirementInterpreter()
        requirement = interpreter.interpret(
            prompt="Build a Python CLI to process invoices.",
            repo_name="invoice-agent",
        )
        fixed_time = datetime(2026, 4, 8, 10, 30, 0, tzinfo=timezone.utc)
        generator = SpecGenerator(now_provider=lambda: fixed_time)

        with TemporaryDirectory() as temp_dir:
            specs_dir = Path(temp_dir) / "specs"
            document = generator.build(requirement=requirement, specs_dir=specs_dir)
            path = generator.write(document)

            self.assertEqual(path.name, "spec-20260408-103000-invoice-agent.md")
            content = path.read_text(encoding="utf-8")
            self.assertIn("language: python", content)
            self.assertIn("source: rule_based", content)
            self.assertIn("Build a python cli to process invoices", content)
            self.assertIn("Prepare output for a dedicated git branch", content)


if __name__ == "__main__":
    unittest.main()
