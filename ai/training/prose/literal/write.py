"""Vote for whole and successive positions after the longest supported ending."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT

HERE = Path(__file__).parent
OUTPUTS = ("one", "three", "one.witnesses", "three.witnesses")


def compile_writer(folder: Path) -> Path:
    """Make the shared-memory writer in a private work directory."""
    exe = folder / "write"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-pthread",
            "-O3",
            HERE / "write.cpp",
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def generate(exe: Path, base: Path, split: str, workers: int, limit: int = 0) -> None:
    """Publish the two predictions and two witness streams after success."""
    if limit < 0 or limit >= 2**32 or not 1 <= workers <= 4:
        raise ValueError("Unsupported limit or worker count")
    inputs = base / "prose"
    output = inputs / "literal"
    output.mkdir(exist_ok=True, parents=True)
    name = f"{split}.{limit}" if limit else split
    with tempfile.TemporaryDirectory(dir=output) as temporary:
        folder = Path(temporary)
        subprocess.run(
            [
                exe,
                base / "links" / "index",
                inputs / "train" / "pages",
                inputs / split,
                folder,
                str(workers),
                str(limit),
            ],
            check=True,
        )
        for file in OUTPUTS:
            (folder / file).replace(output / f"{name}.{file}")


def run(split: str, workers: int, limit: int, *, pilot: bool) -> None:
    """Use all cuts unless limited to the first N in physical order."""
    base = ROOT / "prose" / "pilot" if pilot else ROOT
    output = base / "prose" / "literal"
    output.mkdir(parents=True, exist_ok=True)
    if pilot and split != "dev":
        raise ValueError("The pilot has no test rows")
    with tempfile.TemporaryDirectory(dir=output) as temp:
        generate(compile_writer(Path(temp)), base, split, workers, limit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=4)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    run(args.split, args.workers, args.limit, pilot=args.pilot)
