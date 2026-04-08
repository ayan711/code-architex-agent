"""Git helpers for branch creation and commits."""

from __future__ import annotations

import subprocess
from pathlib import Path


class GitService:
    """Wraps the git commands used by the orchestration flow."""

    def create_or_switch_branch(self, repo_root: Path, branch_name: str) -> None:
        self._ensure_repo(repo_root)
        if self.branch_exists(repo_root, branch_name):
            self._run(repo_root, "switch", branch_name)
        else:
            self._run(repo_root, "switch", "-c", branch_name)

    def branch_exists(self, repo_root: Path, branch_name: str) -> bool:
        result = subprocess.run(
            ["git", "-C", str(repo_root), "show-ref", "--verify", f"refs/heads/{branch_name}"],
            check=False,
            capture_output=True,
            text=True,
        )
        return result.returncode == 0

    def commit_paths(self, repo_root: Path, paths: list[Path], message: str) -> str:
        self._ensure_repo(repo_root)
        relative_paths = [str(path.relative_to(repo_root)) for path in paths]
        self._run(repo_root, "add", "--", *relative_paths)
        self._run(repo_root, "commit", "-m", message)
        return self.current_commit(repo_root)

    def current_commit(self, repo_root: Path) -> str:
        output = self._run(repo_root, "rev-parse", "HEAD")
        return output.stdout.strip()

    def _ensure_repo(self, repo_root: Path) -> None:
        result = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--is-inside-work-tree"],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise ValueError(f"{repo_root} is not a git repository")

    def _run(self, repo_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(repo_root), *args],
            check=True,
            capture_output=True,
            text=True,
        )
