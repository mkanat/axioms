"""Vote on Y…Y alignments after an observed or just-generated X…X."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home


def run(stage: str, split: str, *, pilot: bool) -> None:
    """Write without seeing outcomes and score in a separate process."""
    label = "pilot" if pilot else split
    work = WORK / "repeat" / label
    work.mkdir(exist_ok=True, parents=True)
    base = home(pilot=pilot)
    earlier = WORK / "recur" / label / "replies"
    command = program("repeat/" + stage)
    with TemporaryDirectory(dir=work) as temp:
        out = Path(temp)
        if stage == "write":
            gap = directory(split, pilot=pilot) / "forecasts"
            coverage = subprocess.check_output(
                [command, base, split, gap, earlier, str(int(pilot)), out / "ledger"],
                text=True,
            )
            (out / "coverage").write_text(coverage, encoding="utf-8")
            print(coverage, end="")
        elif stage == "report":
            trial = subprocess.run(
                [command, base, split, earlier, work / "ledger"],
                capture_output=True,
                check=False,
                text=True,
            )
            if trial.returncode:
                raise ValueError(trial.stderr)
            (out / "report").write_text(trial.stdout, encoding="utf-8")
            (out / "scope").write_text(trial.stderr, encoding="utf-8")
            print(trial.stderr, end="")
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
