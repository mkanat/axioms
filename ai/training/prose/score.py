"""Compare two unrestricted continuations or apply issued changes to a literal writer."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from ai.training.prose.run import compile_program, home

LITERAL = ("one", "one_col", "three", "three_col")


def run(split: str, base: str, comparison: str, *, pilot: bool) -> None:
    """Use all available requests, including unsupported last words."""
    folder = home(pilot=pilot)
    exe = compile_program("score", folder)
    alt = [comparison] if comparison in LITERAL else ["file", str(Path(comparison))]
    subprocess.run([exe, folder, split, base, *alt], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("base", choices=LITERAL)
    parser.add_argument("comparison", help="literal name or compact response file path")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(args.split, args.base, args.comparison, pilot=args.pilot)
