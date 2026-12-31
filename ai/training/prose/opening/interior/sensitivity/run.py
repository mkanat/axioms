"""Compute all permitted single-position changes without looking at the replies."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from typing import NamedTuple

from ai.training.prose.opening.interior.run import WORK, directories
from ai.training.prose.opening.run import compile_cpp

HERE = Path(__file__).parent


class Paths(NamedTuple):
    """Shared training observations, original ballots and private outputs."""

    source: Path
    opening: Path
    earlier: Path
    output: Path


def paths(kind: str) -> Paths:
    """Reuse opening tables at their original resolution."""
    dest = WORK / "sensitivity"
    return Paths(*directories(kind), dest if kind == "full" else dest / kind)


def compute(split: str, kind: str) -> None:
    """Write the forecast table atomically before opening any reference words."""
    p = paths(kind)
    p.output.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=p.output) as temp:
        folder = Path(temp)
        executable = compile_cpp(HERE / "probe.cpp", folder)
        output = folder / f"{split}.tracks"
        subprocess.run(
            [executable, p.source, split, p.opening, p.earlier, output], check=True
        )
        output.replace(p.output / output.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--sample", choices=("full", "earlier", "pilot"), default="full"
    )
    args = parser.parse_args()
    if args.sample != "full" and args.split == "test":
        parser.error("Only development has earlier or pilot files")
    compute(args.split, args.sample)
