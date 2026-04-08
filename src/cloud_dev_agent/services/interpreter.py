"""Requirement interpreter implementations for Python-first scaffolding."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Protocol

from ..domain.models import NormalizedRequirement, RequirementSource, SupportedLanguage
from .llm.base import StructuredLLMClient
from .llm.gemini_client import GeminiClient
from .llm.openai_client import OpenAIClient


def _slugify(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return normalized or "request"


def _package_name(value: str) -> str:
    name = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
    if not name:
        name = "app"
    if name[0].isdigit():
        name = f"app_{name}"
    return name


def _title_from_prompt(prompt: str) -> str:
    first_sentence = prompt.strip().split(".")[0].strip()
    if not first_sentence:
        return "Generated Python Boilerplate"
    words = first_sentence.split()
    return " ".join(words[:10]).strip().capitalize()


class RequirementInterpreter:
    """Protocol for converting a raw prompt into a normalized requirement."""

    def interpret(
        self,
        prompt: str,
        repo_name: str,
        language: SupportedLanguage = "python",
        package_name: str | None = None,
    ) -> NormalizedRequirement:
        """Convert a raw prompt into a normalized requirement."""
        raise NotImplementedError


class SupportsInterpret(Protocol):
    """Typing protocol for pluggable interpreters."""

    def interpret(
        self,
        prompt: str,
        repo_name: str,
        language: SupportedLanguage = "python",
        package_name: str | None = None,
    ) -> NormalizedRequirement:
        """Interpret a raw prompt."""


def _infer_app_type(prompt: str) -> str:
    lowered = prompt.lower()
    if "cli" in lowered or "command line" in lowered:
        return "cli"
    if "api" in lowered or "fastapi" in lowered or "flask" in lowered:
        return "api-service"
    if "library" in lowered or "sdk" in lowered:
        return "library"
    if "worker" in lowered or "job" in lowered:
        return "worker"
    return "service"


def _infer_features(prompt: str) -> list[str]:
    lowered = prompt.lower()
    candidates = [
        ("fastapi", "fastapi"),
        ("flask", "flask"),
        ("docker", "docker"),
        ("jwt", "jwt-auth"),
        ("auth", "authentication"),
        ("postgres", "postgres"),
        ("sqlalchemy", "sqlalchemy"),
        ("async", "async"),
        ("webhook", "webhooks"),
        ("cli", "cli"),
        ("testing", "testing"),
    ]
    features = [label for token, label in candidates if token in lowered]
    return features or ["starter-boilerplate"]


def _infer_dependencies(features: list[str], app_type: str) -> list[str]:
    dependencies: list[str] = []
    if app_type == "api-service":
        dependencies.extend(["fastapi", "uvicorn"])
    if "fastapi" in features and "fastapi" not in dependencies:
        dependencies.append("fastapi")
    if "sqlalchemy" in features:
        dependencies.append("sqlalchemy")
    if "postgres" in features:
        dependencies.append("psycopg[binary]")
    if "jwt-auth" in features:
        dependencies.append("python-jose")
    return dependencies


class RuleBasedRequirementInterpreter(RequirementInterpreter):
    """Deterministic fallback interpreter with lightweight heuristics."""

    def interpret(
        self,
        prompt: str,
        repo_name: str,
        language: SupportedLanguage = "python",
        package_name: str | None = None,
    ) -> NormalizedRequirement:
        if language != "python":
            raise ValueError(f"Unsupported language: {language}")

        request_slug = _slugify(repo_name)
        inferred_package = _package_name(package_name or repo_name)
        app_type = _infer_app_type(prompt)
        features = _infer_features(prompt)
        dependencies = _infer_dependencies(features, app_type)

        assumptions = [
            "The target repository allows scaffold generation on a dedicated branch.",
            "Python is the implementation language for the first supported generator.",
            "The initial output is boilerplate intended for further iteration.",
        ]
        acceptance_criteria = [
            "A Markdown spec is generated before implementation begins.",
            "A starter Python project is created with a package, entrypoint, and tests.",
            "The workflow computes a git branch name for the generated output.",
        ]

        return NormalizedRequirement(
            request_slug=request_slug,
            repo_name=repo_name,
            language=language,
            source="rule_based",
            title=_title_from_prompt(prompt),
            summary=prompt.strip(),
            package_name=inferred_package,
            app_type=app_type,
            features=features,
            dependencies=dependencies,
            assumptions=assumptions,
            acceptance_criteria=acceptance_criteria,
        )


@dataclass(frozen=True)
class LLMInterpreterConfig:
    """Configuration for structured-output LLM requirement interpretation."""

    model: str
    temperature: float = 0.2


class LLMRequirementInterpreter(RequirementInterpreter):
    """LLM-backed interpreter that extracts structured requirement data via a provider client."""

    def __init__(
        self,
        client: StructuredLLMClient,
        source: RequirementSource,
        fallback: SupportsInterpret | None = None,
        config: LLMInterpreterConfig | None = None,
    ) -> None:
        self.client = client
        self.source = source
        self.fallback = fallback or RuleBasedRequirementInterpreter()
        if config is None:
            raise ValueError("LLMRequirementInterpreter requires an explicit config.")
        self.config = config

    def interpret(
        self,
        prompt: str,
        repo_name: str,
        language: SupportedLanguage = "python",
        package_name: str | None = None,
    ) -> NormalizedRequirement:
        if language != "python":
            raise ValueError(f"Unsupported language: {language}")

        inferred_package = _package_name(package_name or repo_name)
        request_slug = _slugify(repo_name)

        payload = self.client.generate_json(
            model=self.config.model,
            system_instruction=(
                "You are a software requirements analyst. Convert the user request into a concise, "
                "execution-ready structure for a spec-driven code generation system. "
                "Prefer practical Python boilerplate guidance. "
                "Return only valid JSON that matches the provided schema."
            ),
            prompt=(
                "Interpret this Python project request and extract the minimum structure needed "
                "to generate a Markdown spec and scaffold starter code.\n\n"
                f"Repository name: {repo_name}\n"
                f"Language: {language}\n"
                f"Preferred package name: {inferred_package}\n"
                f"User request: {prompt}\n"
            ),
            response_schema=_gemini_requirement_schema(),
            temperature=self.config.temperature,
        )

        if not payload:
            return self.fallback.interpret(prompt, repo_name, language, package_name)

        assumptions = _coerce_string_list(payload.get("assumptions"))
        acceptance_criteria = _coerce_string_list(payload.get("acceptance_criteria"))
        features = _coerce_string_list(payload.get("features"))
        dependencies = _coerce_string_list(payload.get("dependencies"))

        if not assumptions or not acceptance_criteria:
            return self.fallback.interpret(prompt, repo_name, language, package_name)

        return NormalizedRequirement(
            request_slug=request_slug,
            repo_name=repo_name,
            language=language,
            source=self.source,
            title=str(payload.get("title") or _title_from_prompt(prompt)).strip(),
            summary=str(payload.get("summary") or prompt.strip()).strip(),
            package_name=_package_name(str(payload.get("package_name") or inferred_package)),
            app_type=str(payload.get("app_type") or _infer_app_type(prompt)).strip() or "service",
            features=features or _infer_features(prompt),
            dependencies=dependencies or _infer_dependencies(features, _infer_app_type(prompt)),
            assumptions=assumptions,
            acceptance_criteria=acceptance_criteria,
        )


class CompositeRequirementInterpreter(RequirementInterpreter):
    """Selects Gemini when configured and falls back to deterministic parsing otherwise."""

    def __init__(
        self,
        primaries: list[SupportsInterpret] | None = None,
        fallback: SupportsInterpret | None = None,
    ) -> None:
        self.fallback = fallback or RuleBasedRequirementInterpreter()
        self.primaries = primaries or []

    def interpret(
        self,
        prompt: str,
        repo_name: str,
        language: SupportedLanguage = "python",
        package_name: str | None = None,
    ) -> NormalizedRequirement:
        for primary in self.primaries:
            try:
                return primary.interpret(prompt, repo_name, language, package_name)
            except Exception:
                continue
        return self.fallback.interpret(prompt, repo_name, language, package_name)


def build_requirement_interpreter(
    provider: str = "auto",
    model: str | None = None,
    gemini_model: str | None = None,
    openai_model: str | None = None,
) -> RequirementInterpreter:
    """Construct the configured interpreter stack."""

    rule_based = RuleBasedRequirementInterpreter()
    if provider == "rule-based":
        return rule_based

    api_key = os.getenv("GEMINI_API_KEY")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    gemini = LLMRequirementInterpreter(
        client=GeminiClient(api_key=api_key),
        source="gemini",
        fallback=rule_based,
        config=LLMInterpreterConfig(model=gemini_model or model or "gemini-2.0-flash"),
    )
    openai = LLMRequirementInterpreter(
        client=OpenAIClient(api_key=openai_api_key),
        source="openai",
        fallback=rule_based,
        config=LLMInterpreterConfig(model=openai_model or model or "gpt-4o-mini"),
    )

    if provider == "gemini":
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required when --llm-provider gemini is selected.")
        return gemini

    if provider == "openai":
        if not openai_api_key:
            raise ValueError("OPENAI_API_KEY is required when --llm-provider openai is selected.")
        return openai

    return CompositeRequirementInterpreter(
        primaries=[
            *( [gemini] if api_key else [] ),
            *( [openai] if openai_api_key else [] ),
        ],
        fallback=rule_based,
    )


def _coerce_string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _gemini_requirement_schema() -> dict[str, object]:
    return {
        "type": "OBJECT",
        "properties": {
            "title": {"type": "STRING"},
            "summary": {"type": "STRING"},
            "package_name": {"type": "STRING"},
            "app_type": {"type": "STRING"},
            "features": {"type": "ARRAY", "items": {"type": "STRING"}},
            "dependencies": {"type": "ARRAY", "items": {"type": "STRING"}},
            "assumptions": {"type": "ARRAY", "items": {"type": "STRING"}},
            "acceptance_criteria": {"type": "ARRAY", "items": {"type": "STRING"}},
        },
        "required": [
            "title",
            "summary",
            "package_name",
            "app_type",
            "features",
            "dependencies",
            "assumptions",
            "acceptance_criteria",
        ],
    }
