"""End-to-end orchestration for the Cloud Dev Agent."""

from __future__ import annotations

from pathlib import Path

from ..domain.models import (
    AgentRunRequest,
    ExecutionContext,
    ExecutionTraceEntry,
    GenerationResult,
)
from .contracts import CodeGenerationAgent, PlanningAgent, RequirementAnalyst, SpecAuthor, ValidationAgent
from .delivery import DeliveryCoordinator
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
        interpreter: RequirementAnalyst | None = None,
        spec_generator: SpecAuthor | None = None,
        planner: PlanningAgent | None = None,
        python_generator: CodeGenerationAgent | None = None,
        validator: ValidationAgent | None = None,
        delivery: DeliveryCoordinator | None = None,
    ) -> None:
        self.repo_root = repo_root
        self.interpreter = interpreter or build_requirement_interpreter()
        self.spec_generator = spec_generator or SpecGenerator()
        self.planner = planner or Planner()
        self.python_generator = python_generator or PythonGenerator()
        self.validator = validator or ProjectValidator()
        self.delivery = delivery or DeliveryCoordinator()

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
        request = AgentRunRequest(
            prompt=prompt,
            repo_name=repo_name,
            language=language,
            specs_dir=self.repo_root / Path(specs_dir),
            generated_dir=self.repo_root / Path(generated_dir),
            package_name=package_name,
            create_branch=create_branch,
            commit=commit,
        )
        context = ExecutionContext(request=request, repo_root=self.repo_root)

        self._interpret_requirement(context)
        self._author_spec(context)
        self._build_plan(context)
        self._prepare_branch(context)
        self._generate_code(context)
        self._validate_output(context)
        self._commit_output(context)
        return self._build_result(context)

    def _interpret_requirement(self, context: ExecutionContext) -> None:
        request = context.request
        requirement = self.interpreter.interpret(
            prompt=request.prompt,
            repo_name=request.repo_name,
            language=request.language,
            package_name=request.package_name,
        )
        context.requirement = requirement
        context.trace.append(
            ExecutionTraceEntry(
                role="requirement_analyst",
                actor=type(self.interpreter).__name__,
                action="interpret_requirement",
                status="completed",
                summary=f"Normalized {request.language} request using {requirement.source}.",
                metadata={"source": requirement.source, "app_type": requirement.app_type},
            )
        )

    def _author_spec(self, context: ExecutionContext) -> None:
        assert context.requirement is not None
        document = self.spec_generator.build(
            requirement=context.requirement,
            specs_dir=context.request.specs_dir,
        )
        spec_path = self.spec_generator.write(document)
        context.spec_document = document
        context.spec_path = spec_path
        context.trace.append(
            ExecutionTraceEntry(
                role="spec_author",
                actor=type(self.spec_generator).__name__,
                action="author_spec",
                status="completed",
                summary=f"Created Markdown spec {document.spec_id}.",
                metadata={"spec_path": str(spec_path)},
            )
        )

    def _build_plan(self, context: ExecutionContext) -> None:
        assert context.requirement is not None
        assert context.spec_document is not None
        plan = self.planner.build(
            requirement=context.requirement,
            spec_id=context.spec_document.spec_id,
            generated_dir=context.request.generated_dir,
        )
        context.plan = plan
        context.trace.append(
            ExecutionTraceEntry(
                role="planner",
                actor=type(self.planner).__name__,
                action="build_plan",
                status="completed",
                summary=f"Planned {len(plan.files)} generated files.",
                metadata={"branch_name": plan.branch_name, "project_root": str(plan.project_root)},
            )
        )

    def _prepare_branch(self, context: ExecutionContext) -> None:
        assert context.plan is not None
        self.delivery.prepare_branch(
            repo_root=context.repo_root,
            branch_name=context.plan.branch_name,
            enabled=context.request.create_branch,
        )
        context.trace.append(
            ExecutionTraceEntry(
                role="delivery",
                actor=type(self.delivery).__name__,
                action="prepare_branch",
                status="completed" if context.request.create_branch else "skipped",
                summary=(
                    f"Prepared branch {context.plan.branch_name}."
                    if context.request.create_branch
                    else "Branch creation skipped for this run."
                ),
                metadata={"branch_name": context.plan.branch_name},
            )
        )

    def _generate_code(self, context: ExecutionContext) -> None:
        assert context.requirement is not None
        assert context.plan is not None
        assert context.spec_path is not None
        context.files_written = self.python_generator.generate(
            requirement=context.requirement,
            plan=context.plan,
            spec_path=context.spec_path,
        )
        context.trace.append(
            ExecutionTraceEntry(
                role="generator",
                actor=type(self.python_generator).__name__,
                action="generate_code",
                status="completed",
                summary=f"Wrote {len(context.files_written)} scaffold files.",
                metadata={"project_root": str(context.plan.project_root)},
            )
        )

    def _validate_output(self, context: ExecutionContext) -> None:
        assert context.plan is not None
        report = self.validator.validate(context.plan)
        context.validation_report = report
        context.trace.append(
            ExecutionTraceEntry(
                role="validator",
                actor=type(self.validator).__name__,
                action="validate_output",
                status="completed",
                summary="Validation completed." if report.passed else "Validation reported missing files.",
                metadata={"passed": str(report.passed).lower(), "checks": str(len(report.checks))},
            )
        )

    def _commit_output(self, context: ExecutionContext) -> None:
        assert context.plan is not None
        assert context.spec_document is not None
        assert context.spec_path is not None
        commit_sha = self.delivery.commit_generated(
            repo_root=context.repo_root,
            enabled=context.request.commit,
            spec_path=context.spec_path,
            files_written=context.files_written,
            message=f"Generate Python scaffold for {context.spec_document.spec_id}",
        )
        context.commit_sha = commit_sha
        context.trace.append(
            ExecutionTraceEntry(
                role="delivery",
                actor=type(self.delivery).__name__,
                action="commit_output",
                status="completed" if context.request.commit else "skipped",
                summary=(
                    f"Committed generated output at {commit_sha}."
                    if commit_sha
                    else "Commit skipped for this run."
                ),
                metadata={"branch_name": context.plan.branch_name},
            )
        )

    def _build_result(self, context: ExecutionContext) -> GenerationResult:
        assert context.requirement is not None
        assert context.plan is not None
        assert context.spec_path is not None
        return GenerationResult(
            spec_path=context.spec_path,
            project_root=context.plan.project_root,
            branch_name=context.plan.branch_name,
            requirement_source=context.requirement.source,
            files_written=context.files_written,
            validation_report=context.validation_report,
            commit_sha=context.commit_sha,
            execution_trace=context.trace,
        )
