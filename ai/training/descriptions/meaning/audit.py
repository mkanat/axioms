"""Check ballot denominators and winners with independent set operations."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.prepare import WORK
from ai.training.descriptions.meaning.replay import (
    EXPOSURE,
    HIT,
    STATS,
    picks,
    samples,
    spans,
    stream,
    words,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.meaning.replay import Phrase

type Rank = tuple[Fraction, int, int, int]
type Owners = dict[tuple[int, ...], set[int]]
type Totals = dict[tuple[int, ...], tuple[int, ...]]


def summary(records: list[Phrase]) -> Phrase:
    """Recover the strongest observed arrangement from distinct owner sets."""
    pages = {r[6] for r in records}
    origins = {r[7] for r in records}
    a: Owners = defaultdict(set)
    b: Owners = defaultdict(set)
    for r in records:
        shape = (r[8],)
        a[shape].add(r[7])
        b[shape].add(r[6])
    k = max(a, key=lambda s: (len(a[s]), len(b[s]), -s[0]))
    return len(pages), len(origins), len(a[k]), k[0], len(a), len(b[k])


def verify_summaries(root: Path, phase: int, end: int, observed: Totals) -> None:
    """Check every development candidate including rejected singleton pages."""
    expected = 0
    for j in range(64):
        data: dict[Phrase, list[Phrase]] = defaultdict(list)
        for stage in range(1, phase + 1):
            for row in stream(root / f"hits{stage}.{j}", HIT):
                if row[6] % 5 <= end:
                    data[row[:6]].append(row)
        for key, values in data.items():
            if len({r[6] for r in values}) < 2:
                continue
            if summary(values) != observed[key]:
                raise ValueError((key, summary(values), observed[key]))
            expected += 1
    if expected != len(observed):
        raise ValueError("Unexpected pair inventory")


def verify_margins(root: Path, observed: Totals, end: int) -> None:
    """Form exact article sets and intersections for each relevant expression."""
    left = {words(k[:3]) for k in observed}
    right = {words(k[3:]) for k in observed}
    source: Owners = defaultdict(set)
    target: Owners = defaultdict(set)
    for i, p, q in samples(root, 1, reserve=False):
        if i % 5 > end or not (0 < len(p) <= 2048 and 0 < len(q) <= 64):
            continue
        for h in spans(p):
            if h.value in left:
                source[h.value].add(i)
        for h in spans(q):
            if h.value in right:
                target[h.value].add(i)
    for key, present in observed.items():
        x = source[words(key[:3])]
        y = target[words(key[3:])]
        if (len(x), len(y), len(x & y)) != present:
            raise ValueError((key, present, len(x), len(y), len(x & y)))


def verify_elections(root: Path, step: str, *, details: bool = False) -> None:
    """Use exact fractions and require a sole first choice from each side."""
    candidates: Totals = {}
    margins: Totals = {}
    asks: dict[tuple[int, ...], tuple[Rank, Phrase | None]] = {}
    for r, m in zip(
        stream(root / step, STATS), stream(root / (step + ".f"), EXPOSURE), strict=True
    ):
        if details:
            candidates[r[:6]] = r[6:]
            margins[r[:6]] = m
        rank = Fraction(r[11], m[0] + m[1]), r[8], r[7], r[6]
        for key in ((0, *r[:3], len(words(r[3:6]))), (1, *r[3:6], len(words(r[:3])))):
            if key not in asks or rank > asks[key][0]:
                asks[key] = rank, r
            elif rank == asks[key][0]:
                asks[key] = rank, None
    tally = Counter(r for _, r in asks.values() if r is not None)
    prediction = {
        (words(r[:3]), words(r[3:6])): r[6:10]
        for r, n in tally.items()
        if n == 2 and r[6] >= 3 and min(r[8], r[11]) >= 2
    }
    if prediction != picks(root / (step + ".fraction")):
        raise ValueError("Different reciprocal decisions in " + step)
    if details:
        phase, end = {
            "A": (1, 1),
            "AB": (1, 2),
            "B": (2, 2),
            "p1": (1, 3),
            "p2": (2, 3),
            "p3": (3, 3),
        }[step]
        verify_summaries(root, phase, end, candidates)
        if step == "p3":
            verify_margins(root, margins, end)
    print(
        step,
        len(asks),
        "separate questions,",
        len(prediction),
        "reciprocal choices matched",
        flush=True,
    )


def main() -> None:
    """Verify all elections, with deeper checks on the small rehearsal."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "train"))
    args = parser.parse_args()
    for step in ("A", "AB", "B", "p1", "p2", "p3"):
        verify_elections(WORK / args.split, step, details=args.split == "dev")


if __name__ == "__main__":
    main()
