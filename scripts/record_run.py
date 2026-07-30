#!/usr/bin/env python3
"""Create a searchable, immutable-at-creation research run record."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def git(path: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(path), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not slug:
        raise ValueError("name must contain at least one ASCII letter or digit")
    return slug[:64]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a run record and config snapshot.")
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--command", required=True)
    parser.add_argument("--seed", action="append", default=[])
    parser.add_argument("--environment", help="Environment snapshot name or path")
    parser.add_argument("--runs-dir", default="runs", help="Directory relative to project root")
    args = parser.parse_args()

    root = args.project_root.expanduser().resolve()
    config = args.config.expanduser()
    if not config.is_absolute():
        config = (root / config).resolve()
    if not root.is_dir():
        parser.error(f"project root is not a directory: {root}")
    if not config.is_file():
        parser.error(f"config is not a file: {config}")

    status = git(root, "status", "--porcelain=v1")
    commit = git(root, "rev-parse", "HEAD") or None
    branch = git(root, "branch", "--show-current") or None
    now = datetime.now(timezone.utc)
    run_id = f"{now.strftime('%Y%m%dT%H%M%SZ')}-{slugify(args.name)}"
    run_dir = root / args.runs_dir / run_id
    if run_dir.exists():
        parser.error(f"run directory already exists: {run_dir}")
    run_dir.mkdir(parents=True)

    snapshot_name = f"config.snapshot{config.suffix or '.txt'}"
    snapshot = run_dir / snapshot_name
    shutil.copy2(config, snapshot)

    try:
        config_source = str(config.relative_to(root))
    except ValueError:
        config_source = str(config)

    record = {
        "schema_version": 1,
        "run_id": run_id,
        "name": args.name,
        "created_at_utc": now.isoformat(),
        "status": "planned",
        "git": {
            "commit": commit,
            "branch": branch,
            "dirty": bool(status),
        },
        "command": args.command,
        "config": {
            "source": config_source,
            "snapshot": snapshot_name,
            "sha256": sha256(snapshot),
        },
        "seeds": args.seed,
        "environment": args.environment,
        "data": {},
        "checkpoints": {},
        "metrics": {},
        "artifacts": [],
        "conclusion": None,
    }
    (run_dir / "run.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (run_dir / "notes.md").write_text(
        "# Run notes\n\n"
        "## Hypothesis\n\n"
        "<fill before running>\n\n"
        "## Observations\n\n"
        "<fill during or after running>\n\n"
        "## Conclusion\n\n"
        "<fill after evaluating>\n",
        encoding="utf-8",
    )
    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
