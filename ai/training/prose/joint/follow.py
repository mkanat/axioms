"""Score issued ledgers and check all changes against the alternatives tables."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.publish import winner
from ai.training.prose.joint.review import read
from ai.training.prose.joint.run import HERE, folder, program
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.joint.review import Record


def equal(a: Record, b: Record) -> None:
    """Compare everything but labels."""
    if any(a[k] != b[k] for k in a if k not in {"group", "method"}):
        raise ValueError((a, b))


def find(rows: Sequence[Record], group: str, method: str, horizon: str) -> Record:
    """Expect exactly one row for each comparison."""
    (row,) = (
        r
        for r in rows
        if r["group"] == group and r["method"] == method and r["horizon"] == horizon
    )
    return row


def compare(split: str, measured: Sequence[Record]) -> None:
    """Check both choices and both fallback scores on each horizon."""
    work = folder(pilot=False)
    gap = directory(split, pilot=False)
    old = read(gap / f"{split}.report.tsv")
    chosen = read(work / f"{split}.rules.tsv")
    pairs = read(work / f"{split}.both.tsv")
    dev = HERE / "results" if split == "test" else work
    choices = read(dev / "dev.rules.tsv")
    orders = read(dev / "dev.both.tsv")
    for h, focus in (("1", "firm"), ("6", "main")):
        equal(find(old, "against_one", focus, h), find(measured, "file", focus, h))
        for entry in chosen:
            if entry["horizon"] == h and entry["group"] == "gap":
                equal(entry, find(old, "against_strong", entry["method"], h))
        for name in ("rare", "gap"):
            match = find(chosen, name, winner(choices, name, h), h)
            equal(match, find(measured, "file", name, h))
            equal(match, find(pairs, "both", name + "_only", h))
        best = find(pairs, "both", winner(orders, "both", h), h)
        equal(best, find(measured, "file", "combined", h))


def report(split: str, *, pilot: bool) -> None:
    """Check a fixed sample of whole articles for new placements."""
    work = folder(pilot=pilot)
    with TemporaryDirectory(dir=work) as temp:
        output = Path(temp) / "report"
        args: list[str | Path] = [
            program("follow"),
            home(pilot=pilot),
            split,
            work,
            directory(split, pilot=pilot),
        ]
        if pilot:
            empty = Path(temp) / "empty"
            empty.touch()
            args.append(empty)
        with output.open("w", encoding="utf-8") as f:
            subprocess.run(args, stdout=f, check=True)
        if not pilot:
            compare(split, read(output))
        output.replace(work / f"{split}.follow.tsv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    report(args.split, pilot=args.pilot)
