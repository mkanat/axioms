"""Choose six-position continuations from witness rows in the training index."""

from __future__ import annotations

import argparse
import subprocess

from ai.training.completion.index import ROOT
from ai.training.recurrence.survey import DIRECTORY, compile_program


def run(name: str, split: str) -> None:
    """Build and run the writer."""
    index = ROOT / name / "index"
    out = DIRECTORY / name
    subprocess.run([compile_program("write"), index, out, split], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("name", default="encyclopedia", nargs="?")
    args = parser.parse_args()
    run(args.name, args.split)
