"""Extend each observed Collection at its specific training occurrence."""

from __future__ import annotations

import argparse
import subprocess
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.run import compile_scan


def layout(n: int, size: int) -> tuple[tuple[int, ...], ...]:
    """List the aligned position sets, preserving the three-position ordering."""
    return tuple(
        q
        for q in combinations(range(n), size)
        if q[-1] - q[0] <= 5 and (n == 6 or q[0] < 5 <= q[-1])
    )


def run(root: Path, split: str) -> None:
    """Save the first simultaneous occurrence for each position set."""
    base = root / "prose" / "overlap"
    directory = base / "depth"
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as temp:
        stage = Path(temp)
        (stage / "depth").mkdir()
        subprocess.run(
            [
                compile_scan("depth/observe", stage),
                root / "links" / "index" / "text",
                base / "collections" / split,
                stage,
            ],
            check=True,
        )
        result = directory / split
        result.mkdir(exist_ok=True)
        for name in ("orders", "cross"):
            (stage / name).replace(result / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
