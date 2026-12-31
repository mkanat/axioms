"""Compare a single changed spacing with one changed spelling at equal cost."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.run import WORK, folder, program
from ai.training.prose.run import home


def run(stage: str, split: str, *, pilot: bool) -> None:
    """Retain the maximal observed placements for independent inspection."""
    base = home(pilot=pilot)
    name = "pilot" if pilot else split
    dest = WORK / "spacing" / name
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as temp:
        out = Path(temp)
        args = [program("spacing/" + stage), base, split, str(int(pilot))]
        if stage == "report":
            args.extend([folder(pilot=pilot), dest])
        subprocess.run([*args, out], check=True)
        for file in out.iterdir():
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
