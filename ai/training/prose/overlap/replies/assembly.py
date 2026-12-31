"""Check all contiguous ways to assemble new sixes from available material."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import Records, numbers
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.replies.exact import Openings, unsupplied
from ai.training.prose.overlap.replies.groups import GROUPS, directory, ledgers
from ai.training.prose.overlap.replies.stream import FIELDS, INTERVALS

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.audit import Answer

SETS = tuple((i, j) for i in range(6) for j in range(i + 1, 7))
BIT = {q: 1 << i for i, q in enumerate(SETS)}
ALL = tuple(sum(BIT[(i, j)] for i, j in SETS if j - i == k) for k in range(1, 7))


def partition(code: int) -> int:
    """Represent the intervals produced by five yes-or-no cut decisions."""
    ends = [0, *(i + 1 for i in range(5) if code & (1 << i)), 6]
    return sum(BIT[(x, y)] for x, y in pairwise(ends))


PARTS = sorted((partition(code) for code in range(32)), key=int.bit_count)
SOURCES = ("training", "training_opening", "article", "all")


def minimum(mask: int) -> int:
    """Find the fewest consecutive pieces or zero for no such partition."""
    return next((p.bit_count() for p in PARTS if mask & p == p), 0)


def width(mask: int) -> int:
    """Find the largest k where all consecutive k-position pieces are available."""
    return next((k for k, m in enumerate(ALL) if mask & m != m), 6)


def available(text: memoryview[int], words: Answer) -> int:
    """Mark each exact substring. Every answer Mass is positive, so End stops it."""
    starts = {x: [i for i, w in enumerate(words) if w == x] for x in words}
    mask = 0
    for pos, x in enumerate(text):
        if x not in starts:
            continue
        for i in starts[x]:
            for j in range(i, min(6, len(text) - pos + i)):
                if text[pos + j - i] != words[j]:
                    break
                mask |= BIT[(i, j + 1)]
    return mask


def training(words: Answer, hits: Answer, unknown: int) -> int:
    """Use all fifteen multiple-position training tests and six singletons."""
    multiple = sum(BIT[q] for q, p in zip(INTERVALS, hits, strict=True) if p)
    return multiple | sum(BIT[(j, j + 1)] for j, x in enumerate(words) if x < unknown)


class Totals:
    """Accumulate the two distributions for four different sets of sources."""

    def __init__(self) -> None:
        """Keep an explicit zero for unavailable combinations."""
        self.n = 0
        self.pieces = [[0] * 7 for _ in SOURCES]
        self.sizes = [[0] * 7 for _ in SOURCES]

    def record(self, t: int, e: int, p: int) -> None:
        """Count all sources without presuming how the writer used them."""
        if (t | e | p) & BIT[(0, 6)]:
            raise ValueError("Whole answer already available")
        for i, mask in enumerate((t, t | p, e | p, t | e | p)):
            self.pieces[i][minimum(mask)] += 1
            self.sizes[i][width(mask)] += 1
        self.n += 1

    def show(self, ledger: str, panel: str) -> None:
        """Give the separate frequency at each width and partition size."""
        for i, name in enumerate(SOURCES):
            print(ledger, panel, name, self.n, *self.pieces[i], *self.sizes[i])


def places(
    context: Openings, row: int, start: int, words: Answer, hits: Answer
) -> tuple[int, int, int]:
    """Observe training, completed earlier paragraphs and the current prefix."""
    data = context.data
    first = data.starts[bisect_left(context.pages, context.pages[row])]
    cut = data.starts[row]
    return (
        training(words, hits, context.unknown),
        available(data.text[first:cut], words),
        available(data.text[cut:start], words),
    )


def report(data: Records, batch: str) -> None:
    """Use only exact unsupplied matches and retain the order of the ledger."""
    base = data.root / "prose"
    sources = ledgers(base, data.split, batch)
    work = directory(base, data.split, sources)
    context = Openings(data)
    hits = iter(read(FIELDS, work / "hits"))
    sites = iter(numbers(work / "positions"))
    print("writer panel source n n0 n1 n2 n3 n4 n5 n6 k0 k1 k2 k3 k4 k5 k6")
    for source in sources:
        all_cases, disjoint = Totals(), Totals()
        stop = 0
        for rid, words in unsupplied(source, work, sites):
            row_hits = next(hits)
            if data.six[rid]:
                continue
            row = bisect_right(context.starts, rid) - 1
            start = rid + row + 3
            if tuple(data.text[start : start + 6]) != words:
                continue
            masks = places(context, row, start, words, row_hits)
            all_cases.record(*masks)
            if start >= stop:
                disjoint.record(*masks)
                stop = start + 6
        all_cases.show(source.name, "all")
        disjoint.show(source.name, "disjoint")
    if next(sites, None) is not None or next(hits, None) is not None:
        raise ValueError("Unused evidence")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("batch", choices=GROUPS)
    args = parser.parse_args()
    report(Records(ROOT, args.split), args.batch)
