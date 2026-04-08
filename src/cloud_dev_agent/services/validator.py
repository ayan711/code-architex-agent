"""Validation helpers for generated projects."""

from __future__ import annotations

from pathlib import Path

from ..domain.models import ImplementationPlan, ValidationReport


class ProjectValidator:
    """Performs a minimal file-presence validation for generated output."""

    def validate(self, plan: ImplementationPlan) -> ValidationReport:
        checks: list[str] = []
        missing_files: list[Path] = []
        for item in plan.files:
            target = plan.project_root / item.relative_path
            if target.exists():
                checks.append(f"exists:{item.relative_path}")
            else:
                missing_files.append(item.relative_path)
        if missing_files:
            checks.extend(f"missing:{path}" for path in missing_files)
        return ValidationReport(passed=not missing_files, checks=checks)
