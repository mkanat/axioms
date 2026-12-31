"""Verify unrestricted first sites against the earlier joint search at every offset."""

from __future__ import annotations

import argparse
from array import array
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.collections.audit import OFFSETS
from ai.training.prose.overlap.collections.run import WITNESS
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.joint.mobility.equal.report import SHAPES, trials
from ai.training.prose.overlap.replies.joint.mobility.equal.run import directory, strict
from ai.training.prose.overlap.replies.joint.mobility.report import PAIRS, key

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.joint.mobility.equal.report import Sites


def first(work: Path, source: Path) -> dict[int, Answer]:
    """Keep all ten earliest sites for each ordered triple in this comparison."""
    table: dict[int, Answer] = {
        key(row[x], row[y], row[5]): ()
        for row in read(SIX, work / "words")
        for x, y in PAIRS
    }
    with source.open("rb") as stream:
        while rows := stream.read(WITNESS.size * 16384):
            for data in WITNESS.iter_unpack(rows):
                k = key(data[0], data[1], data[2])
                if k in table:
                    if table[k]:
                        raise ValueError("Repeated joint record")
                    table[k] = data[3:]
    if () in table.values():
        raise ValueError("Ordered triple absent from earlier search")
    print("distinct ordered triples", len(table), flush=True)
    return table


def validate(s: Sites, width: int, size: int) -> None:
    """Check both rank bounds and their relation to the absolute positions."""
    if not s.k:
        if any(s[2:]):
            raise ValueError("Found a rank for a missing triple")
        return
    if not (
        1 <= s.first <= s.last <= s.n
        and 2 <= s.start <= s.stop < size - width
        and s.k - 1 <= s.last - s.first <= s.stop - s.start
        and (s.k == 1) == (s.first == s.last) == (s.start == s.stop)
    ):
        raise ValueError("Inconsistent occurrence ranks")


def check(
    row: Answer, block: tuple[Sites, ...], table: dict[int, Answer], size: int
) -> Iterator[tuple[int, int, int, int, int, int]]:
    """Check all first sites, opportunities, and the paired original locations."""
    n: dict[tuple[int, int], int] = {}
    original: dict[int, tuple[int, int, int]] = {}
    for shape, s in zip(SHAPES, block, strict=True):
        x, y = PAIRS[shape.pair]
        g, j = shape.fixed, shape.new
        m, d = abs(g - j), max(g, j)
        validate(s, d, size)
        if table[key(row[x], row[y], row[5])][OFFSETS.index((m, d))] != s.start:
            raise ValueError("Direct triple scan and fixed pairs disagree")
        if n.setdefault((g, d), s.n) != s.n:
            raise ValueError("Two counts for the same opportunities")
        if j == shape.old:
            evidence = (s.k, s.start, s.stop)
            if original.setdefault(shape.pair, evidence) != evidence:
                raise ValueError("The two directions give different observations")
        yield s.stop, m, d, row[x], row[y], row[5]
    for g in range(1, 6):
        counts = [n[(g, d)] for d in range(max(g, 2), 6)]
        if counts != sorted(counts, reverse=True):
            raise ValueError("More opportunities at a longer reach")


def audit(root: Path, split: str) -> None:
    """Check the strict panel, its sites and a systematic sample of final witnesses."""
    base = root / "prose"
    work = directory(base, split)
    before = base / "overlap" / "replies" / "joint" / split
    table = first(work, before / "witnesses")
    words = read(SIX, work / "words")
    training = root / "links" / "index" / "text"
    n = training.stat().st_size // 4
    count = found = 0
    sample = []
    for (trial, mask), item in zip(strict(base, split), trials(work), strict=True):
        if trial.question != item.question or mask != item.shared:
            raise ValueError("An opening or its shared mask changed")
        item.retained()
        for row, block in ((trial.issued, item.issued), (trial.rival, item.rival)):
            if row != next(words):
                raise ValueError("Candidate changed")
            for last in check(row, block, table, n):
                count += 1
                if last[0]:
                    if found % 3001 == 0:
                        sample.append(last)
                    found += 1
    if next(words, None) is not None:
        raise ValueError("Unexpected additional candidate")
    print("positions checked", count, "positive", found, "absent", count - found)
    with training.open("rb") as stream:
        for pos, m, d, x, y, c in sorted(sample):
            stream.seek(pos * 4)
            text = array("I", stream.read(4 * (d + 1)))
            if 0 in text or (text[0], text[m], text[d]) != (x, y, c):
                raise ValueError("Missing last witness")
    print("last training sites reread", len(sample))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    audit(ROOT, args.split)
