"""Build, hash and evaluate a concealed assignment test at signed positions."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from ai.training.simple.mobility.transfer.run import (
    EDITIONS,
    HOME,
    OUT,
    PARTS,
    compile_tool,
    digest,
    links,
    vocabulary,
)
from ai.training.simple.mobility.transfer.score import verified


def stronger(root: Path, dest: Path) -> None:
    """Overlay the two strongest-partner screens supplied by the learner."""
    labels = vocabulary(dest)
    primary = {
        (e.x, e.y): i for i, e in enumerate(links(labels, root / "exchanges.tsv"))
    }
    flags = array("I", [0]) * len(primary)
    for bit, name in enumerate(("initial", "final")):
        for e in links(labels, root / "strong" / f"{name}-strict.tsv"):
            flags[primary[(e.x, e.y)]] |= 1 << bit
    (dest / "strong").write_bytes(flags.tobytes())
    digest([dest / "strong"], dest / "strong.sha256")


def issue(create: Path, judge: Path, dest: Path, folder: Path, side: str) -> None:
    """Conceal the assignment. Save all decisions separately from the actual labels."""
    verified(dest / "strong.sha256")
    verified(folder / "issued.sha256")
    subprocess.run([create, dest, folder, side], check=True)
    digest([folder / f for f in ("questions", "solutions")], folder / "sampled.sha256")
    subprocess.run(
        [judge, dest, folder / "questions", side, folder / "choices"], check=True
    )
    digest([folder / "choices"], folder / "chosen.sha256")


def tally(program: Path, dest: Path, folder: Path, side: str) -> None:
    """Read the concealed assignments after writing all choices."""
    for name in ("sampled", "chosen", "scored"):
        verified(folder / f"{name}.sha256")
    subprocess.run([program, dest, folder, side], check=True)
    digest(
        [folder / n for n in ("positions.tsv", "transitions.tsv", "influence.tsv")],
        folder / "tallied.sha256",
    )


def main() -> None:
    """Run on existing unpaired introductions to keep the sample constant."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("strong", *PARTS))
    parser.add_argument("--side", choices=EDITIONS)
    parser.add_argument("--different", action="store_true")
    parser.add_argument("--phase", choices=("issue", "tally", "both"), default="both")
    args = parser.parse_args()
    verified(OUT / "train.sha256")
    if args.part == "strong":
        stronger(HOME / "mobility", OUT)
        return
    root = OUT / "different" if args.different else OUT
    pair = (
        (compile_tool(OUT, "questions"), compile_tool(OUT, "assign"))
        if args.phase != "tally"
        else None
    )
    score = compile_tool(OUT, "tally") if args.phase != "issue" else None
    for side in (args.side,) if args.side else EDITIONS:
        folder = root / f"{args.part}.{side}"
        print(folder, flush=True)
        if pair:
            issue(*pair, OUT, folder, side)
        if score:
            tally(score, OUT, folder, side)


if __name__ == "__main__":
    main()
