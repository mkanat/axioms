"""Reconcile each compacted text and real occurrence with its training article."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.prose.run import compile_program, home
from ai.training.prose.scale.checks.cohort import TAGS

if TYPE_CHECKING:
    from pathlib import Path


def run(base: Path, stage: str, tags: list[str]) -> None:
    """Check in two independent passes. No evaluation text is required."""
    exe = compile_program("scale/checks/verify", base)
    if stage == "rows":
        if tags:
            raise ValueError("Rows require all draws")
        subprocess.run([exe, "rows", base], check=True)
        return
    print("tag\tpositions\tspellings\tlinks", flush=True)
    for label in tags or TAGS:
        if label not in TAGS:
            raise ValueError(label)
        subprocess.run([exe, "index", base / "prose" / "scale" / label], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("rows", "index"))
    parser.add_argument("--tag", choices=TAGS, action="append")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(home(pilot=args.pilot), args.stage, args.tag or [])
