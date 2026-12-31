"""Count alternative positions at the same number of eligible training sites."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import batched, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.replies.joint.mobility.equal.run import (
    META,
    RECORD,
    directory,
)
from ai.training.prose.overlap.replies.joint.mobility.report import PAIRS, compare
from ai.training.prose.overlap.replies.joint.run import Case, sources

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer


class Shape(NamedTuple):
    """Identify a visible pair, the moving Mass and its old and new distances."""

    pair: int
    role: int
    fixed: int
    old: int
    new: int


def shapes() -> Iterator[Shape]:
    """Keep the visible order, always with C to the right of both X and Y."""
    for i, (x, y) in enumerate(PAIRS):
        for j in range(6 - y, 6):
            yield Shape(i, 0, 5 - y, 5 - x, j)
        for j in range(1, 5 - x):
            yield Shape(i, 1, 5 - x, 5 - y, j)


SHAPES = tuple(shapes())
METHODS = ("opportunities", "more", "first", "last", "ends")
METRICS = tuple(f"{name}_{m}" for name in ("X", "Y") for m in METHODS)


class Sites(NamedTuple):
    """Training opportunities, observations, extreme ranks and start positions."""

    n: int
    k: int
    first: int
    last: int
    start: int
    stop: int

    def restrict(self, limit: int) -> tuple[bool, bool, bool]:
        """Test the first, last and two-ended subsets of exactly this size."""
        if not 0 <= limit <= self.n:
            raise ValueError("Insufficient sites")
        return (
            0 < self.first <= limit,
            self.last > self.n - limit,
            0 < self.first <= (limit + 1) // 2 or self.last > self.n - limit // 2,
        )

    def scores(self, limit: int) -> Answer:
        """Count pair opportunities and four measures of occupancy, one per place."""
        return self.n, int(self.k > 0), *self.restrict(limit)


class Trial(NamedTuple):
    """Measure each competing reply on the same sixty placement questions."""

    question: Case
    shared: int
    issued: tuple[Sites, ...]
    rival: tuple[Sites, ...]

    def retained(self) -> int:
        """Keep shared triples supported in both roles under every restriction."""
        keep = self.shared
        for s, a, b in zip(SHAPES, self.issued, self.rival, strict=True):
            if s.new == s.old:
                for sites in a, b:
                    if bool(sites.k) != bool(self.shared & (1 << s.pair)):
                        raise ValueError("Original joint observation changed")
                    if not all(sites.restrict(min(a.n, b.n))):
                        keep &= ~(1 << s.pair)
        return keep

    def compare(self, shared: int) -> Answer:
        """Compare sums over all other possible positions of the specified pairs."""
        delta = [0] * len(METRICS)
        for s, a, b in zip(SHAPES, self.issued, self.rival, strict=True):
            if s.new == s.old or not (shared >> s.pair) & 1:
                continue
            limit = min(a.n, b.n)
            for i, (x, y) in enumerate(
                zip(a.scores(limit), b.scores(limit), strict=True)
            ):
                delta[len(METHODS) * s.role + i] += x - y
        return tuple(compare(d, 0) for d in delta)


def trials(work: Path) -> Iterator[Trial]:
    """Require exactly two complete observations per competing opening."""
    groups = read(META, work / "groups")
    blocks = batched(starmap(Sites, read(RECORD, work / "sites")), len(SHAPES))
    for fields, pair in zip(groups, batched(blocks, 2), strict=True):
        a, b = pair
        if len(b) != len(SHAPES):
            raise ValueError("Incomplete placement block")
        yield Trial(Case(*fields[:-1]), fields[-1], a, b)


class Counts:
    """Retain all openings, including those that no longer have shared triples."""

    def __init__(self) -> None:
        """Count openings, original and retained triples, plus each preference."""
        self.n = self.shared = self.kept = self.empty = 0
        self.values = [[0] * 3 for _ in METRICS]

    def add(self, shared: int, kept: int, choice: Answer) -> None:
        """Record all preferences in issued, tie and rival order."""
        self.n += 1
        self.shared += shared.bit_count()
        self.kept += kept.bit_count()
        self.empty += not kept
        for group, result in zip(self.values, choice, strict=True):
            group[result] += 1

    def fields(self) -> Iterator[str]:
        """Separate all counts with spaces and the three preference counts by /."""
        yield from map(str, (self.n, self.shared, self.kept, self.empty))
        for group in self.values:
            yield "/".join(map(str, group))


def panels(trial: Trial) -> Iterator[str]:
    """Keep the original full, all-positive, alphabetic, sparse and short controls."""
    yield "all"
    if trial.shared.bit_count() == 10:
        yield "ten"
    if trial.question.lexical:
        yield "lexical"
    if trial.question.sparse:
        yield "sparse"
    if trial.question.short:
        yield "short"


def report(base: Path, split: str) -> None:
    """Compare with all original shared triples and those surviving the restrictions."""
    methods = [source.name for source, _ in sources(base, split)]
    rows: dict[tuple[str, str, str], Counts] = defaultdict(Counts)
    for trial in trials(directory(base, split)):
        q = trial.question
        label = "issued" if q.own else "rival" if q.other else "neither"
        keep = trial.retained()
        original = trial.compare(trial.shared)
        surviving = trial.compare(keep)
        for name in panels(trial):
            checks = [(name, original), ("surviving_" + name, surviving)]
            if keep == trial.shared:
                checks.append(("complete_" + name, original))
            for group, values in checks:
                for outcome in ("all", label):
                    row = rows[(methods[q.method], group, outcome)]
                    row.add(trial.shared, keep, values)
    print("writer panel correct n shared kept empty", *METRICS)
    for labels, counts in sorted(rows.items()):
        print(*labels, *counts.fields())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    report(ROOT / "prose", args.split)
