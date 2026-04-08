"""End-to-end orchestration for the Cloud Dev Agent."""

from __future__ import annotations

from pathlib import Path

from ..domain.models import GenerationResult
from .git_service import GitService
from .interpreter import RequirementInterpreter, build_requirement_interpreter
from .planner import Planner
from .python_generator import PythonGenerator
from .spec_generator import SpecGenerator
from .validator import ProjectValidator


class CloudDevAgent:
    """Coordinates the prompt-to-spec-to-code workflow."""

    def __init__(
        self,
        repo_root: Path,
        interpreter: RequirementInterpreter | None = None,
        spec_generator: SpecGenerator | None = None,
        planner: Planner | None = None,
        python_generator: PythonGenerator | None = None,
        validator: ProjectValidator | None = None,
        git_service: GitService | None = None,
    ) -> None:
        self.repo_root = repo_root
        self.interpreter = interpreter or build_requirement_interpreter()
        self.spec_generator = spec_generator or SpecGenerator()
        self.planner = planner or Planner()
        self.python_generator = python_generator or PythonGenerator()
        self.validator = validator or ProjectValidator()
        self.git_service = git_service or GitService()

    def run(
        self,
        prompt: str,
        repo_name: str,
        language: str = "python",
        specs_dir: Path | str = Path("specs"),
        generated_dir: Path | str = Path("generated"),
        package_name: str | None = None,
        create_branch: bool = False,
        commit: bool = False,
    ) -> GenerationResult:
        absolute_specs_dir = self.repo_root / Path(specs_dir)
        absolute_generated_dir = self.repo_root / Path(generated_dir)

        requirement = self.interpreter.interpret(
            prompt=prompt,
            repo_name=repo_name,
            language=language,
            package_name=package_name,
        )
        document = self.spec_generator.build(requirement=requirement, specs_dir=absolute_specs_dir)
        plan = self.planner.build(
            requirement=requirement,
            spec_id=document.spec_id,
            generated_dir=absolute_generated_dir,
        )

        if create_branch:
            self.git_service.create_or_switch_branch(self.repo_root, plan.branch_name)

        spec_path = self.spec_generator.write(document)
        files_written = self.python_generator.generate(requirement=requirement, plan=plan, spec_path=spec_path)
        validation_report = self.validator.validate(plan)

        commit_sha = None
        if commit:
            paths_to_commit = [spec_path, *files_written]
            message = f"Generate Python scaffold for {document.spec_id}"
            commit_sha = self.git_service.commit_paths(self.repo_root, paths_to_commit, message)

        return GenerationResult(
            spec_path=spec_path,
            project_root=plan.project_root,
            branch_name=plan.branch_name,
            files_written=files_written,
            validation_report=validation_report,
            commit_sha=commit_sha,
        )
