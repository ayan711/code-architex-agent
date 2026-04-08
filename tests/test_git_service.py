from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from cloud_dev_agent.services.git_service import GitService


class GitServiceTests(unittest.TestCase):
    def test_creates_branch_and_commit(self) -> None:
        with TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            self._run(repo_root, "init")
            self._run(repo_root, "config", "user.name", "Test User")
            self._run(repo_root, "config", "user.email", "test@example.com")

            tracked_file = repo_root / "README.md"
            tracked_file.write_text("# temp repo\n", encoding="utf-8")
            self._run(repo_root, "add", "README.md")
            self._run(repo_root, "commit", "-m", "Initial commit")

            service = GitService()
            service.create_or_switch_branch(repo_root, "feature/spec-1-example")
            self.assertTrue(service.branch_exists(repo_root, "feature/spec-1-example"))

            generated_file = repo_root / "generated.txt"
            generated_file.write_text("generated\n", encoding="utf-8")
            commit_sha = service.commit_paths(
                repo_root,
                paths=[generated_file],
                message="Add generated file",
            )

            self.assertEqual(len(commit_sha), 40)

    def _run(self, repo_root: Path, *args: str) -> None:
        subprocess.run(
            ["git", "-C", str(repo_root), *args],
            check=True,
            capture_output=True,
            text=True,
        )


if __name__ == "__main__":
    unittest.main()
