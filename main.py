"""Run the Phase 1 talent pipeline on sample (or provided) inputs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow running without installing the package
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from talent_pipeline.graph import run_pipeline  # noqa: E402


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Talent Pipeline Agent — Phase 1")
    parser.add_argument(
        "--resume",
        type=Path,
        default=ROOT / "data" / "sample_resume.txt",
        help="Path to resume plain text",
    )
    parser.add_argument(
        "--job",
        type=Path,
        default=ROOT / "data" / "sample_job_description.txt",
        help="Path to job description plain text",
    )
    args = parser.parse_args()

    result = run_pipeline(
        resume_text=_read_text(args.resume),
        job_description=_read_text(args.job),
    )
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
