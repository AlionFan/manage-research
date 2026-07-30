#!/usr/bin/env python3
"""Read-only audit of a computational research project."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


KNOWN_FILES = (
    "PROJECT.md",
    "BASELINE.md",
    "environment.yml",
    "environment.yaml",
    "requirements.txt",
    "requirements-dev.txt",
    "requirements.lock",
    "poetry.lock",
    "pyproject.toml",
    "uv.lock",
    "Pipfile.lock",
    "conda-lock.yml",
    "Dockerfile",
    "compose.yaml",
    "dvc.yaml",
    "wandb",
    "mlruns",
)


def run_git(path: Path, *args: str) -> tuple[int, str]:
    result = subprocess.run(
        ["git", "-C", str(path), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect repository identity and reproducibility files without changing them."
    )
    parser.add_argument("path", type=Path, help="Project directory to inspect")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    path = args.path.expanduser().resolve()
    if not path.is_dir():
        parser.error(f"not a directory: {path}")

    root_code, git_root = run_git(path, "rev-parse", "--show-toplevel")
    is_repo = root_code == 0
    report: dict[str, object] = {
        "path": str(path),
        "is_git_repository": is_repo,
        "reproducibility_files": [
            name for name in KNOWN_FILES if (path / name).exists()
        ],
    }

    if is_repo:
        _, branch = run_git(path, "branch", "--show-current")
        _, commit = run_git(path, "rev-parse", "HEAD")
        _, status = run_git(path, "status", "--porcelain=v1")
        _, remotes = run_git(path, "remote", "-v")
        _, tags = run_git(path, "tag", "--points-at", "HEAD")
        report.update(
            {
                "git_root": git_root,
                "branch": branch or "(detached)",
                "commit": commit,
                "dirty": bool(status),
                "status_entries": len(status.splitlines()) if status else 0,
                "tags_at_head": tags.splitlines() if tags else [],
                "remotes": remotes.splitlines() if remotes else [],
                "nested_path": Path(git_root) != path,
            }
        )

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        for key, value in report.items():
            if isinstance(value, list):
                rendered = ", ".join(str(item) for item in value) or "(none)"
            else:
                rendered = str(value)
            print(f"{key}: {rendered}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
