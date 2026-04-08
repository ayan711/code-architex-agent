from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from cloud_dev_agent.services.interpreter import RuleBasedRequirementInterpreter
from cloud_dev_agent.services.planner import Planner
from cloud_dev_agent.services.python_generator import PythonGenerator


class PythonGeneratorTests(unittest.TestCase):
    def test_generates_python_project_files(self) -> None:
        interpreter = RuleBasedRequirementInterpreter()
        requirement = interpreter.interpret(
            prompt="Create a Python service that summarizes sales data.",
            repo_name="sales-agent",
        )
        planner = Planner()

        with TemporaryDirectory() as temp_dir:
            generated_dir = Path(temp_dir) / "generated"
            plan = planner.build(
                requirement=requirement,
                spec_id="spec-20260408-120000-sales-agent",
                generated_dir=generated_dir,
            )

            generator = PythonGenerator()
            files_written = generator.generate(
                requirement=requirement,
                plan=plan,
                spec_path=Path("specs/spec-20260408-120000-sales-agent.md"),
            )

            self.assertEqual(len(files_written), 6)
            main_module = plan.project_root / "src" / requirement.package_name / "main.py"
            test_module = plan.project_root / "tests" / "test_main.py"
            self.assertTrue(main_module.exists())
            self.assertTrue(test_module.exists())
            self.assertIn(requirement.summary, main_module.read_text(encoding="utf-8"))
            self.assertIn(requirement.app_type, main_module.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
