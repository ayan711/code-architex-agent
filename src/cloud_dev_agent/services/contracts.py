"""Role-oriented service contracts for future multi-agent expansion."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from ..domain.models import ImplementationPlan, NormalizedRequirement, SpecDocument, ValidationReport


class RequirementAnalyst(Protocol):
    """Produces a normalized requirement from a raw request."""

    def interpret(
        self,
        prompt: str,
        repo_name: str,
        language: str = "python",
        package_name: str | None = None,
    ) -> NormalizedRequirement:
        """Interpret the user request."""


class SpecAuthor(Protocol):
    """Builds and persists a Markdown spec."""

    def build(self, requirement: NormalizedRequirement, specs_dir: Path) -> SpecDocument:
        """Build a spec document."""

    def write(self, document: SpecDocument) -> Path:
        """Persist a spec document."""


class PlanningAgent(Protocol):
    """Turns a spec into an implementation plan."""

    def build(self, requirement: NormalizedRequirement, spec_id: str, generated_dir: Path) -> ImplementationPlan:
        """Build the implementation plan."""


class CodeGenerationAgent(Protocol):
    """Produces code artifacts from a plan."""

    def generate(
        self,
        requirement: NormalizedRequirement,
        plan: ImplementationPlan,
        spec_path: Path,
    ) -> list[Path]:
        """Write generated files and return the paths."""


class ValidationAgent(Protocol):
    """Validates generated output."""

    def validate(self, plan: ImplementationPlan) -> ValidationReport:
        """Validate the generated project."""
