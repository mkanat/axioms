"""Pair whole passages with no exposure vote, rarity gate or link denominator."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.editions.unpaired.align.run import compile_cpp, export, inventories

if TYPE_CHECKING:
    from ai.training.editions.unpaired.align.run import Pair

METHODS = (
    "first",
    "second",
    "third",
    "topic",
    "opposite",
    "rotate",
    "normalized",
    "screened",
)


def discover(left: Path, right: Path, out: Path) -> dict[str, list[Pair]]:
    """Return independent indices. Only the last two controls use exposure."""
    a, b, _, _ = inventories(left, right, out)
    with tempfile.TemporaryDirectory(dir=out) as directory:
        program = compile_cpp(Path(directory), Path(__file__).with_name("origins.cpp"))
        subprocess.run([program, out / "left.txt", out / "right.txt", out], check=True)
    return {name: export(out, name, a, b) for name in METHODS}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    discover(args.left, args.right, args.out)
