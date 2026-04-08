"""Delivery coordination for branch creation and commits."""

from __future__ import annotations

from pathlib import Path

from .git_service import GitService


class DeliveryCoordinator:
    """Encapsulates git delivery so it can become a delegated role later."""

    def __init__(self, git_service: GitService | None = None) -> None:
        self.git_service = git_service or GitService()

    def prepare_branch(self, repo_root: Path, branch_name: str, enabled: bool) -> None:
        if not enabled:
            return
        self.git_service.create_or_switch_branch(repo_root, branch_name)

    def commit_generated(
        self,
        repo_root: Path,
        *,
        enabled: bool,
        spec_path: Path,
        files_written: list[Path],
        message: str,
    ) -> str | None:
        if not enabled:
            return None
        return self.git_service.commit_paths(repo_root, [spec_path, *files_written], message)
