"""Core domain models for the Cloud Dev Agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Literal

SupportedLanguage = Literal["python"]
RequirementSource = Literal["rule_based", "gemini", "openai"]
AgentRole = Literal[
    "requirement_analyst",
    "spec_author",
    "planner",
    "generator",
    "validator",
    "delivery",
]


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
class AgentRunRequest:
    """Invocation payload for a single agent run."""

    prompt: str
    repo_name: str
    language: SupportedLanguage
    specs_dir: Path
    generated_dir: Path
    package_name: str | None = None
    create_branch: bool = False
    commit: bool = False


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
class ExecutionTraceEntry:
    """Trace record for one pipeline stage."""

    role: AgentRole
    actor: str
    action: str
    status: Literal["completed", "skipped"]
    summary: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class ExecutionContext:
    """Mutable orchestration state shared across pipeline stages."""

    request: AgentRunRequest
    repo_root: Path
    requirement: NormalizedRequirement | None = None
    spec_document: SpecDocument | None = None
    spec_path: Path | None = None
    plan: ImplementationPlan | None = None
    files_written: list[Path] = field(default_factory=list)
    validation_report: ValidationReport | None = None
    commit_sha: str | None = None
    trace: list[ExecutionTraceEntry] = field(default_factory=list)


@dataclass(frozen=True)
class GenerationResult:
    """Aggregate outcome returned by the orchestrator."""

    spec_path: Path
    project_root: Path
    branch_name: str
    requirement_source: RequirementSource
    files_written: list[Path] = field(default_factory=list)
    validation_report: ValidationReport | None = None
    commit_sha: str | None = None
    execution_trace: list[ExecutionTraceEntry] = field(default_factory=list)
