"""Compare designated and incidental observations after a generated first return."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home


def run(stage: str, split: str, *, pilot: bool) -> None:
    """Publish ballots before reading author words or article screens."""
    name = "pilot" if pilot else split
    original = WORK / "exchange" / name / "whole"
    dest = WORK / "carry" / name
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as temp:
        work = Path(temp)
        args = [program("carry/" + stage), home(pilot=pilot), split, original]
        if stage == "report":
            args.append(dest / "rows")
        subprocess.run([*args, work], check=True)
        for file in work.iterdir():
            file.replace(dest / file.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("write", "report"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Only the development rehearsal exists")
    run(args.stage, args.split, pilot=args.pilot)
