"""Verify the selected panels, every joint reading and aligned contiguous decisions."""

from __future__ import annotations

import argparse
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import UNAVAILABLE, numbers
from ai.training.prose.overlap.collections.audit import (
    confirm,
    replay,
    restore,
    verify_cells,
)
from ai.training.prose.overlap.collections.report import ACROSS, INSIDE
from ai.training.prose.overlap.collections.run import CROSS
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.joint.report import WIDE, assignments
from ai.training.prose.overlap.replies.joint.run import Case, records, sources

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.exposure import Ledger
    from ai.training.prose.overlap.replies.joint.report import Observation
    from ai.training.prose.overlap.replies.joint.run import Opening, Reply


ARCS = tuple((i, j) for i in range(5) for j in range(5, 6 + i))
PAIRS = tuple(combinations(range(6), 2))
INTERIOR = tuple(1 << i for i, t in enumerate(INSIDE.triples) if t[-1] - t[0] == 2)
CROSSING = tuple(1 << i for i, t in enumerate(ACROSS.triples) if t[-1] - t[0] == 2)


def across(reply: Reply, *, first: bool = False) -> bool:
    """Read the five or fifteen directed offsets directly."""
    return all(
        mask & (1 << (j - i - 1))
        for mask, (i, j) in zip(reply.cells[15:], ARCS, strict=True)
        if not first or j == 5
    )


def internal(reply: Reply) -> bool:
    """Read every interior signed offset directly."""
    return all(
        mask & (1 << (j - i - 1))
        for mask, (i, j) in zip(reply.cells[:15], PAIRS, strict=True)
    )


def comparison(q: Opening) -> bool:
    """Check the optional three-way comparison without using its stored flags."""
    a, e, f = q.author, q.emitted, q.fallback
    return bool(
        q.tag[0]
        and q.tag[1]
        and not q.tag[3]
        and q.width < 5
        and len({a.words, e.words, f.words}) == 3
        and all(across(r) and internal(r) for r in (a, e, f))
    )


def match(a: Reply, b: Reply) -> int:
    """Measure initial agreement directly on slices of the two replies."""
    return max(n for n in range(7) if a.words[:n] == b.words[:n])


def selected(
    methods: list[tuple[Ledger, Path]], letters: bytes
) -> Iterator[tuple[Case, Opening, memoryview[int]]]:
    """Recompute all panel flags and retain only eligible observations."""
    for i, (ledger, path) in enumerate(methods):
        widths = numbers(path / "one.widths")
        for j, item in enumerate(records(path, ledger.fallback)):
            a, e, f = item.author, item.emitted, item.fallback
            if any(0 in q.words or UNAVAILABLE in q.words for q in (a, e, f)):
                continue
            if (
                e.words == f.words
                or not across(e, first=True)
                or not across(f, first=True)
            ):
                continue
            first = e.words[0] != f.words[0]
            full = across(e) and across(f)
            if first or full:
                words = (*item.cut[-5:], a.words[0], e.words[0], f.words[0])
                expected = Case(
                    i,
                    j,
                    item.cut[0],
                    item.cut[3],
                    item.width <= 4,
                    item.seen == 0,
                    first,
                    min(map(letters.__getitem__, words)) != 0,
                    full,
                    comparison(item),
                    match(a, e),
                    match(a, f),
                )
                yield expected, item, widths[7 * j + 1 : 7 * j + 7]


def widths(
    row: Answer, reference: Answer, control: memoryview[int], seen: Observation
) -> int:
    """Count all contiguous triples independently available at author positions."""
    bits = [seen.crossing & m for m in CROSSING] + [seen.interior & m for m in INTERIOR]
    total = 0
    for j, (length, bit) in enumerate(zip(control, bits, strict=True)):
        if row[j : j + 3] == reference[j : j + 3]:
            if bool(bit) != (length >= 3):
                raise ValueError("Contiguous triple differs from literal observation")
            total += 1
    return total


def check(methods: list[tuple[Ledger, Path]], letters: bytes, work: Path) -> None:
    """Check the alignment of competing replies and independently available widths."""
    questions = selected(methods, letters)
    words = zip(read(SIX, work / "orders"), read(CROSS, work / "cross"), strict=True)
    total = checked = 0
    for (q, item, control), (question, evidence) in zip(
        questions, assignments(work), strict=True
    ):
        if q != question:
            raise ValueError("Panel selection differs")
        rows = (item.emitted, item.fallback, item.author)
        for i, seen in enumerate(evidence):
            inside, cross = next(words)
            if inside != rows[i].words or cross != item.cut[-5:] + inside[:5]:
                raise ValueError("Incorrectly aligned proposal")
            if (i == 1 or (i == 0 and item.seen)) and seen.interior.bit_count() != 20:
                raise ValueError("Missing interior triple in observed reply")
            if i == 1 and item.width >= 5 and seen.crossing.bit_count() != 40:
                raise ValueError("Missing crossing triple in wide literal alignment")
            left = item.cut[-2:]
            checked += widths(left + inside, left + item.author.words, control, seen)
        total += 1
    if next(words, None) is not None:
        raise ValueError("Unused proposal records")
    print("questions reselected", total, "contiguous comparisons", checked, flush=True)


def audit(train: Path, work: Path, *, pilot: bool = False) -> None:
    """Check each recorded position, every projected cell and pilot negatives."""
    if pilot:
        replay(train, work)
    confirm(train, work)
    table = restore(work)
    n = verify_cells(
        work / "orders", SIX, numbers(work / "orders.cells"), INSIDE, table
    )
    wide = tuple(row[0] for row in read(WIDE, work / "cross.cells"))
    m = verify_cells(work / "cross", CROSS, wide, ACROSS, table)
    if m != n:
        raise ValueError("Unpaired interior and crossing tables")
    print("candidate sets checked", n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    base = ROOT / "prose"
    directory = base / "overlap" / "replies" / "joint" / args.split
    check(
        sources(base, args.split),
        (base / args.split / "letters").read_bytes(),
        directory,
    )
    audit(ROOT / "links" / "index" / "text", directory)
