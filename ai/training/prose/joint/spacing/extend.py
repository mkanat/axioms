"""Ask about both spacing intervals using evidence outside the chosen article."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.run import WORK, folder, program
from ai.training.prose.run import home


def run(stage: str, split: str, *, pilot: bool) -> None:
    """Record the outside proof before checking the next author words."""
    name = "pilot" if pilot else split
    dest = WORK / "spacing" / name
    with TemporaryDirectory(dir=dest) as temp:
        out = Path(temp)
        if stage == "write":
            command = program("spacing/extend")
            source = directory(split, pilot=pilot) / "forecasts"
            args = [command, home(pilot=pilot), split, source, dest, out]
        else:
            command = program("spacing/interval")
            args = [
                command,
                home(pilot=pilot),
                split,
                str(int(pilot)),
                folder(pilot=pilot),
                dest,
                out,
            ]
        subprocess.run(args, check=True)
        for file in out.iterdir():
            file.replace(dest / file.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("write", "report"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use only the development rehearsal")
    run(args.stage, args.split, pilot=args.pilot)
