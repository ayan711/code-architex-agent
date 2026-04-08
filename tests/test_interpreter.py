from __future__ import annotations

import unittest

from cloud_dev_agent.services.interpreter import (
    CompositeRequirementInterpreter,
    LLMInterpreterConfig,
    LLMRequirementInterpreter,
    RuleBasedRequirementInterpreter,
)


class StubGeminiClient:
    def generate_json(self, **_: object) -> dict[str, object]:
        return {
            "title": "Build a FastAPI auth service",
            "summary": "Build a FastAPI service with JWT auth and Docker support.",
            "package_name": "auth_service",
            "app_type": "api-service",
            "features": ["fastapi", "jwt-auth", "docker"],
            "dependencies": ["fastapi", "uvicorn", "python-jose"],
            "assumptions": ["Docker is available in the delivery environment."],
            "acceptance_criteria": ["The service starts and exposes an authenticated route."],
        }


class InterpreterTests(unittest.TestCase):
    def test_rule_based_interpreter_infers_shape(self) -> None:
        interpreter = RuleBasedRequirementInterpreter()

        requirement = interpreter.interpret(
            prompt="Build a Python CLI that processes invoices and writes reports.",
            repo_name="invoice-agent",
        )

        self.assertEqual(requirement.source, "rule_based")
        self.assertEqual(requirement.app_type, "cli")
        self.assertIn("cli", requirement.features)

    def test_llm_interpreter_maps_structured_response(self) -> None:
        interpreter = LLMRequirementInterpreter(
            client=StubGeminiClient(),
            source="gemini",
            config=LLMInterpreterConfig(model="gemini-2.0-flash"),
        )

        requirement = interpreter.interpret(
            prompt="Build a FastAPI service with JWT auth and Docker support.",
            repo_name="auth-service",
        )

        self.assertEqual(requirement.source, "gemini")
        self.assertEqual(requirement.app_type, "api-service")
        self.assertIn("fastapi", requirement.features)
        self.assertIn("python-jose", requirement.dependencies)

    def test_composite_falls_back_when_primary_fails(self) -> None:
        class FailingInterpreter:
            def interpret(self, *args: object, **kwargs: object):
                raise RuntimeError("simulated failure")

        composite = CompositeRequirementInterpreter(
            primaries=[FailingInterpreter()],
            fallback=RuleBasedRequirementInterpreter(),
        )

        requirement = composite.interpret(
            prompt="Build a Python worker that processes queue jobs.",
            repo_name="worker-agent",
        )

        self.assertEqual(requirement.source, "rule_based")


if __name__ == "__main__":
    unittest.main()
