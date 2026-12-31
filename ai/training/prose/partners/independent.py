"""Find four different spellings with witnesses on ten different articles."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import defaultdict
from itertools import combinations
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.exchange import Profiles
from ai.training.prose.partners.frames import frames, supported
from ai.training.prose.partners.outcomes import Counts, References
from ai.training.prose.partners.records import integers, panels

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.frames import Frames, Row
    from ai.training.prose.partners.records import Panel

type Edge = tuple[int, int]
PROOF = Struct("<12I")


def articles(edges: list[Edge], skip: set[int]) -> Iterator[tuple[int, ...]]:
    """Choose two matching row pairs whose four articles are different."""
    available = [e for e in edges if e[0] not in skip and e[1] not in skip]
    for a, b in combinations(available, 2):
        if a[0] not in b and a[1] not in b:
            yield a + b


def separate(left: list[Edge], right: list[Edge], direct: int) -> tuple[int, ...]:
    """Require nine distinct articles in addition to the donor's article."""
    if len(left) > len(right):
        result = separate(right, left, direct)
        return result[4:] + result[:4]
    if next(articles(right, {direct}), None) is None:
        return ()
    for first in articles(left, {direct}):
        other = next(articles(right, {direct, *first}), None)
        if other:
            return first + other
    return ()


class Evidence:
    """Check a winning donor for possible reuse of a spelling or article."""

    def __init__(self, base: Path) -> None:
        """Load witness positions and article boundaries in training only."""
        self.profiles = Profiles(base / "prose" / "partners")
        self.starts = integers(base / "links" / "index" / "starts")
        self.pages = integers(base / "prose" / "train" / "pages")

    def page(self, position: int) -> int:
        """Get one actual training article number."""
        return self.pages[bisect_right(self.starts, position) - 1]

    def edges(
        self, a: dict[int, Row], b: dict[int, Row], x: Frames, y: Frames
    ) -> list[Edge]:
        """Name every pair of articles jointly witnessing two signed positions."""
        first = [self.page(pos) for pos in a]
        second = [self.page(pos) for pos in b]
        pairs = {
            (first[i], second[j])
            for key in x.keys() & y.keys()
            for i in x[key]
            for j in y[key]
            if first[i] != second[j]
        }
        return sorted(pairs)

    def inspect(self, p: Panel) -> tuple[bool, Words]:
        """Search all eligible intermediate z for one ten-article account."""
        if p.one.width != 1 or not p.votes["reciprocal"].column:
            raise ValueError("Expected a winning new placement")
        d = p.donors[p.votes["reciprocal"].column - 1]
        f = d.words[0]
        if f in {p.x, d.y}:
            return False, ()
        side = 1 - d.page % 2
        rows = self.profiles.examples
        x, y = rows(p.x, side, {p.left}), rows(d.y, side, {p.left})
        left = self.edges(x, y, frames(list(x.values())), frames(list(y.values())))
        after = rows(f, side, {p.x, d.y})
        anchor = frames(list(after.values()))
        different = False
        for z in sorted({r.right[0] for r in x.values()} - {0, p.x, d.y, f}):
            other = rows(z, side, {p.x, d.y})
            if len(other) < 2:
                continue
            target = frames(list(other.values()))
            if not supported(anchor, target)[1]:
                continue
            different = True
            right = self.edges(after, other, anchor, target)
            for pos, row in x.items():
                if row.right[0] != z:
                    continue
                direct = self.page(pos)
                proof = separate(left, right, direct)
                if proof:
                    if len({d.page, direct, *proof}) != 10:
                        raise ValueError("A reused page in the article proof")
                    return True, (p.number, z, d.page, direct, *proof)
        return different, ()


def run(base: Path, split: str) -> None:
    """Score a subset of fixed choices with or without a disjoint proof."""
    work = base / "prose" / "partners"
    checks = Evidence(base)
    refs = References(base, split)
    results: dict[tuple[int | str, ...], Counts] = defaultdict(Counts)
    with (work / f"{split}.proofs").open("wb") as ledger:
        for p in panels(work, split):
            if p.one.width != 1 or not p.votes["reciprocal"].column:
                continue
            distinct, proof = checks.inspect(p)
            if proof:
                ledger.write(PROOF.pack(*proof))
            t = refs.recover(p)
            for name, kept in (
                ("all", True),
                ("different", distinct),
                ("separate", bool(proof)),
                ("clear_separate", bool(proof) and t.clear),
            ):
                if kept:
                    for rule in ("one", "admitted_twice", "reciprocal"):
                        flags = 24 if rule == "one" else 28
                        results[(name, rule)].add(t, p.choice(rule), 0, flags)
    write_table(work / f"{split}.independent.tsv", "scope rule", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
