"""Collect eligible training rows and align them on the two observed anchors."""

from __future__ import annotations

import argparse
import subprocess

from ai.training.completion.index import ROOT
from ai.training.recurrence.survey import DIRECTORY, compile_program, prepare


def run(name: str) -> None:
    """Search training rows for recurring Collections, then count all opportunities."""
    index = ROOT / name / "index"
    out = DIRECTORY / name
    prepare(index, out)
    subprocess.run([compile_program("align"), index, out], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", default="encyclopedia", nargs="?")
    run(parser.parse_args().name)
