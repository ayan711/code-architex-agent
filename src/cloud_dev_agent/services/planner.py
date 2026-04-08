"""Implementation planning for supported generators."""

from __future__ import annotations

from pathlib import Path

from ..domain.models import ImplementationPlan, NormalizedRequirement, PlannedFile


class Planner:
    """Produces a deterministic plan from the spec and normalized requirement."""

    def build(self, requirement: NormalizedRequirement, spec_id: str, generated_dir: Path) -> ImplementationPlan:
        project_root = generated_dir / spec_id
        branch_name = f"feature/{spec_id}-{requirement.request_slug}"
        files = [
            PlannedFile(relative_path=Path("README.md"), description="Project overview and usage instructions."),
            PlannedFile(relative_path=Path("pyproject.toml"), description="Python packaging metadata."),
            PlannedFile(relative_path=Path(".gitignore"), description="Common Python ignore rules."),
            PlannedFile(
                relative_path=Path("src") / requirement.package_name / "__init__.py",
                description="Package marker.",
            ),
            PlannedFile(
                relative_path=Path("src") / requirement.package_name / "main.py",
                description="Entrypoint with starter logic.",
            ),
            PlannedFile(
                relative_path=Path("tests") / "test_main.py",
                description="Basic test coverage for the generated entrypoint.",
            ),
        ]
        return ImplementationPlan(
            spec_id=spec_id,
            branch_name=branch_name,
            project_root=project_root,
            files=files,
        )
