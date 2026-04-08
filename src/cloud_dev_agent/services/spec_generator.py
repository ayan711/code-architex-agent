"""Markdown spec generation for the Cloud Dev Agent."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from ..domain.models import NormalizedRequirement, SpecDocument


class SpecGenerator:
    """Builds and persists Markdown specs from normalized requirements."""

    def __init__(self, now_provider=None) -> None:
        self._now_provider = now_provider or (lambda: datetime.now(timezone.utc))

    def build(self, requirement: NormalizedRequirement, specs_dir: Path) -> SpecDocument:
        created_at = self._now_provider()
        spec_id = f"spec-{created_at:%Y%m%d-%H%M%S}-{requirement.request_slug}"
        path = specs_dir / f"{spec_id}.md"
        markdown = self._render(spec_id=spec_id, created_at=created_at, requirement=requirement)
        return SpecDocument(
            spec_id=spec_id,
            created_at=created_at,
            path=path,
            markdown=markdown,
            requirement=requirement,
        )

    def write(self, document: SpecDocument) -> Path:
        document.path.parent.mkdir(parents=True, exist_ok=True)
        document.path.write_text(document.markdown, encoding="utf-8")
        return document.path

    def _render(
        self,
        spec_id: str,
        created_at: datetime,
        requirement: NormalizedRequirement,
    ) -> str:
        assumptions = "\n".join(f"- {item}" for item in requirement.assumptions)
        acceptance = "\n".join(f"- {item}" for item in requirement.acceptance_criteria)
        features = "\n".join(f"- {item}" for item in requirement.features) or "- starter-boilerplate"
        dependencies = "\n".join(f"- {item}" for item in requirement.dependencies) or "- standard-library"
        return f"""---
spec_id: {spec_id}
created_at: {created_at.isoformat()}
repo: {requirement.repo_name}
language: {requirement.language}
package_name: {requirement.package_name}
source: {requirement.source}
app_type: {requirement.app_type}
status: draft
---

# {requirement.title}

## User Goal
{requirement.summary}

## Scope
- Interpret the requirement into a normalized spec
- Generate Python boilerplate from the approved spec
- Prepare output for a dedicated git branch

## Requirement Shape
- Source: {requirement.source}
- App Type: {requirement.app_type}

## Features
{features}

## Suggested Dependencies
{dependencies}

## Assumptions
{assumptions}

## Acceptance Criteria
{acceptance}

## Implementation Notes
- Python is the only supported language in this initial slice.
- Generated files should remain easy to extend as broader language support is added.
"""
