"""Construct six positions from multiple origins on the eligible literal ties."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.simple.mobility.transfer.run import (
    EDITIONS,
    OUT,
    PARTS,
    compile_tool,
    digest,
)
from ai.training.simple.mobility.transfer.score import verified

if TYPE_CHECKING:
    from pathlib import Path


def run(writer: Path, readback: Path, dest: Path, folder: Path, side: str) -> None:
    """Replay only after committing all the constructed continuations to disk."""
    verified(folder / "issued.sha256")
    verified(folder / "refined.sha256")
    subprocess.run([writer, dest, folder, side], check=True)
    digest([folder / "constructed"], folder / "constructed.sha256")
    verified(folder / "scored.sha256")
    subprocess.run([readback, dest, folder, side], check=True)
    digest(
        [folder / name for name in ("construction.tsv", "construction_cases.tsv")],
        folder / "replayed.sha256",
    )


def main() -> None:
    """Measure every trial on each eligible unpaired opening."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PARTS)
    parser.add_argument("--side", choices=EDITIONS)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    root = OUT / "different" if args.different else OUT
    verified(OUT / "train.sha256")
    writer = compile_tool(OUT, "construct")
    readback = compile_tool(OUT, "readback")
    for part in args.parts:
        for side in (args.side,) if args.side else EDITIONS:
            folder = root / f"{part}.{side}"
            print(folder, flush=True)
            run(writer, readback, OUT, folder, side)


if __name__ == "__main__":
    main()
