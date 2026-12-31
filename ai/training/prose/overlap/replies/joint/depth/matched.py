"""Measure preferences after all signed and contiguous positions tie."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.replies.joint.depth.report import (
    EVIDENCE,
    TIGHT,
    Author,
    Count,
    observations,
    panels,
)
from ai.training.prose.overlap.replies.joint.depth.run import WRITERS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.overlap.replies.joint.depth.report import Evidence


def width(e: Evidence) -> int:
    """Return the shared length in visible positions, zero for unequal evidence."""
    if not e.paired():
        return 0
    tight = sum(TIGHT.values())
    if (e.issued ^ e.rival) & tight:
        return 0
    length = (e.issued & tight).bit_count()
    if length == 5 and (e.issued != e.rival or e.issued != (1 << 31) - 1):
        raise ValueError("Complete alignment must support every set")
    return length


def report(base: Path, split: str, work: Path) -> None:
    """Compare cases where a strict preference can only come from gaps."""
    author = Author(base, split, work)
    counts: dict[tuple[str, str, str], Count] = defaultdict(Count)
    for e in observations(work):
        k = width(e)
        if not k:
            continue
        q = e.choice
        actual = author.read(q)
        best = (
            "issued"
            if actual.word == q.issued
            else "rival"
            if actual.word == q.rival
            else "neither"
        )
        marks = e.result()
        for panel in (*panels(e, actual), f"width{k}"):
            key = WRITERS[q.writer], panel
            counts[(*key, "all")].record(marks)
            counts[(*key, best)].record(marks)
    print("writer panel correct n", *EVIDENCE)
    for key, count in sorted(counts.items()):
        count.show(*key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes development only")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    source = root / "prose"
    report(
        source,
        args.split,
        source / "overlap" / "replies" / "joint" / "depth" / args.split,
    )
