"""Apply one reader per prompt with and without re-aligning after each Mass."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home


def run(stage: str, split: str, *, pilot: bool) -> None:
    """Preserve reply ledgers before any comparisons with author answers."""
    label = "pilot" if pilot else split
    work = WORK / "recur" / label
    work.mkdir(exist_ok=True, parents=True)
    base = home(pilot=pilot)
    with TemporaryDirectory(dir=work) as temp:
        out = Path(temp)
        command = program("recur/" + stage)
        if stage == "write":
            gap = directory(split, pilot=pilot) / "forecasts"
            transfer = WORK / "exchange" / label
            subprocess.run(
                [command, base, split, gap, transfer, str(int(pilot)), out / "replies"],
                check=True,
            )
        elif stage == "report":
            subprocess.run([command, base, split, work / "replies", out], check=True)
        else:
            raise ValueError(stage)
        for artifact in out.iterdir():
            artifact.replace(work / artifact.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("write", "report"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use pilot development only")
    run(args.stage, args.split, pilot=args.pilot)
