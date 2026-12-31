"""Generate the three comparison files before opening the answers."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.opening.reference.events import WORK
from ai.training.prose.opening.run import compile_cpp

CODE = Path(__file__).parent
VIEWS = ("plain", "linked", "both")


def assemble(split: str, operation: str) -> None:
    """Keep incomplete products private until the corresponding pass succeeds."""
    dest = WORK / split
    with TemporaryDirectory(dir=dest) as tmp:
        work = Path(tmp)
        if operation == "write":
            exe = compile_cpp(CODE / "decide.cpp", work)
            with (work / "written").open("w", encoding="ascii") as out:
                for view in VIEWS:
                    subprocess.run(
                        [exe, ROOT, split, dest, view, work / f"{view}.answers"],
                        check=True,
                        stdout=out,
                    )
        else:
            exe = compile_cpp(CODE / "occupants.cpp", work)
            if operation == "estimate":
                subprocess.run([exe, ROOT, split, dest, "estimate"], check=True)
                return
            with (work / "matrix").open("w", encoding="ascii") as out:
                subprocess.run([exe, ROOT, split, dest, work], check=True, stdout=out)
        for item in work.iterdir():
            if item != exe:
                item.replace(dest / item.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["estimate", "train", "write"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    assemble(args.split, args.operation)
