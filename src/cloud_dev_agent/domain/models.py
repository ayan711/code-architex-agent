"""Core domain models for the Cloud Dev Agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Literal

SupportedLanguage = Literal["python"]
RequirementSource = Literal["rule_based", "gemini", "openai"]


@dataclass(frozen=True)
class NormalizedRequirement:
    """Structured requirement derived from the user's raw prompt."""

    request_slug: str
    repo_name: str
    language: SupportedLanguage
    source: RequirementSource
    title: str
    summary: str
    package_name: str
    app_type: str
    features: list[str]
    dependencies: list[str]
    assumptions: list[str]
    acceptance_criteria: list[str]


@dataclass(frozen=True)
class SpecDocument:
    """Persisted specification used as the execution contract."""

    spec_id: str
    created_at: datetime
    path: Path
    markdown: str
    requirement: NormalizedRequirement


@dataclass(frozen=True)
class PlannedFile:
    """A single file the generator is expected to create."""

    relative_path: Path
    description: str


@dataclass(frozen=True)
class ImplementationPlan:
    """Plan of record for the generation step."""

    spec_id: str
    branch_name: str
    project_root: Path
    files: list[PlannedFile]


@dataclass(frozen=True)
class ValidationReport:
    """Simple validation result for a generation run."""

    passed: bool
    checks: list[str]


@dataclass(frozen=True)
class GenerationResult:
    """Aggregate outcome returned by the orchestrator."""

    spec_path: Path
    project_root: Path
    branch_name: str
    files_written: list[Path] = field(default_factory=list)
    validation_report: ValidationReport | None = None
    commit_sha: str | None = None
