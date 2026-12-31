"""Trace the next placements, displaying the two voting orders and the words emitted."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.write.live import prompts
from ai.training.simple.write.prepare import WORK
from ai.training.simple.write.run import HERE, selection


def main() -> None:
    """Show the origin and evidence for each new decision from the frozen writer."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="ordinary opening")
    parser.add_argument("--prefix", default="", help="Simple text visible so far")
    parser.add_argument("--steps", type=int, default=6, choices=range(1, 37))
    args = parser.parse_args()
    request = next(prompts([args.source + "\t" + args.prefix], ready=False))
    with TemporaryDirectory(dir=WORK) as tmp:
        file = Path(tmp) / "explain"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / "explain.cpp",
                "-o",
                file,
            ],
            check=True,
        )
        subprocess.run(
            [file, WORK / "ordinary.pairs", *selection(), str(args.steps)],
            check=True,
            text=True,
            input=request,
        )


if __name__ == "__main__":
    main()
