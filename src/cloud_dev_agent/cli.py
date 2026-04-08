"""CLI entrypoint for the Cloud Dev Agent."""

from __future__ import annotations

import argparse
from pathlib import Path

from .services.interpreter import build_requirement_interpreter
from .services.orchestrator import CloudDevAgent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cloud-dev-agent",
        description="Generate a Markdown spec and Python boilerplate from a requirement.",
    )
    parser.add_argument("prompt", help="Natural-language requirement to interpret.")
    parser.add_argument(
        "--repo-name",
        required=True,
        help="Logical repository or project name for the generated scaffold.",
    )
    parser.add_argument(
        "--language",
        default="python",
        choices=["python"],
        help="Implementation language. Python is currently supported.",
    )
    parser.add_argument(
        "--llm-provider",
        default="auto",
        choices=["auto", "gemini", "openai", "rule-based"],
        help="Requirement interpretation provider. 'auto' tries configured LLM backends, else falls back.",
    )
    parser.add_argument(
        "--gemini-model",
        default="gemini-2.0-flash",
        help="Gemini model name used when Gemini interpretation is enabled.",
    )
    parser.add_argument(
        "--openai-model",
        default="gpt-4o-mini",
        help="OpenAI model name used when OpenAI interpretation is enabled.",
    )
    parser.add_argument(
        "--specs-dir",
        default="specs",
        help="Directory where generated Markdown specs are stored.",
    )
    parser.add_argument(
        "--generated-dir",
        default="generated",
        help="Directory where generated projects are written.",
    )
    parser.add_argument(
        "--package-name",
        default=None,
        help="Optional Python package name override.",
    )
    parser.add_argument(
        "--create-branch",
        action="store_true",
        help="Create or switch to the generated git branch before writing output.",
    )
    parser.add_argument(
        "--commit",
        action="store_true",
        help="Commit generated changes after creation. Requires --create-branch.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.commit and not args.create_branch:
        parser.error("--commit requires --create-branch")

    interpreter = build_requirement_interpreter(
        provider=args.llm_provider,
        gemini_model=args.gemini_model,
        openai_model=args.openai_model,
    )
    agent = CloudDevAgent(repo_root=Path.cwd(), interpreter=interpreter)
    result = agent.run(
        prompt=args.prompt,
        repo_name=args.repo_name,
        language=args.language,
        specs_dir=Path(args.specs_dir),
        generated_dir=Path(args.generated_dir),
        package_name=args.package_name,
        create_branch=args.create_branch,
        commit=args.commit,
    )

    print(f"Spec: {result.spec_path}")
    print(f"Project: {result.project_root}")
    print(f"Branch: {result.branch_name}")
    print(f"Files written: {len(result.files_written)}")
    if result.commit_sha:
        print(f"Commit: {result.commit_sha}")
