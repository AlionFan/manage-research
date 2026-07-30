#!/usr/bin/env python3
"""Capture a reviewable Python/Conda environment snapshot."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def capture(command: list[str], destination: Path) -> dict[str, object]:
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if result.returncode == 0:
        destination.write_text(result.stdout, encoding="utf-8")
    return {
        "command": command,
        "file": destination.name,
        "returncode": result.returncode,
        "stderr": result.stderr.strip(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Capture platform, pip, Conda, and GPU information into a new directory."
    )
    parser.add_argument("--output", required=True, type=Path, help="New snapshot directory")
    args = parser.parse_args()

    output = args.output.expanduser().resolve()
    if output.exists():
        if not output.is_dir():
            parser.error(f"output path is not a directory: {output}")
        if any(output.iterdir()):
            parser.error(f"output directory is not empty: {output}")
    output.mkdir(parents=True, exist_ok=True)

    platform_info = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python_version": sys.version,
        "python_executable": sys.executable,
        "conda_environment": os.environ.get("CONDA_DEFAULT_ENV"),
        "cuda_home": os.environ.get("CUDA_HOME"),
        "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
    }
    (output / "platform.json").write_text(
        json.dumps(platform_info, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    captures = [
        capture(
            [sys.executable, "-m", "pip", "freeze", "--all"],
            output / "requirements-pip-lock.txt",
        )
    ]

    conda = shutil.which("conda")
    if conda:
        captures.extend(
            [
                capture(
                    [conda, "env", "export", "--from-history"],
                    output / "environment.yml",
                ),
                capture(
                    [conda, "list", "--explicit"],
                    output / "environment-explicit.txt",
                ),
            ]
        )

    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        captures.append(
            capture(
                [
                    nvidia_smi,
                    "--query-gpu=name,driver_version",
                    "--format=csv,noheader",
                ],
                output / "nvidia-smi.txt",
            )
        )

    (output / "capture-report.json").write_text(
        json.dumps(captures, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    failures = [item for item in captures if item["returncode"] != 0]
    dependency_snapshot_succeeded = any(
        item["returncode"] == 0
        and item["file"]
        in {
            "requirements-pip-lock.txt",
            "environment.yml",
            "environment-explicit.txt",
        }
        for item in captures
    )
    print(f"Snapshot written to {output}")
    if failures:
        print(
            f"{len(failures)} optional or unavailable capture command(s) failed; "
            "inspect capture-report.json."
        )
    if not dependency_snapshot_succeeded:
        print("No dependency snapshot succeeded.")
        return 1
    print("Inspect snapshots for private indexes and absolute paths before committing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
