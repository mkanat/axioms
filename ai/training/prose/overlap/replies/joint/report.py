"""Compare the same competing replies on contiguous and gapped joint evidence."""

from __future__ import annotations

import argparse
from collections import defaultdict
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.collections.report import ACROSS, INSIDE
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.replies.joint.run import META, Case, sources

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


type Scores = tuple[int, int, int]
WORD = Struct("<I")
WIDE = Struct("<Q")
LOCAL = (1 << len(INSIDE.triples)) - 1


class Observation(NamedTuple):
    """The two sets of observations relative to one proposed continuation."""

    crossing: int
    interior: int

    def scores(self, *, first: bool) -> Scores:
        """Use contiguous, gapped and combined joint sets separately."""
        bits = self.crossing & ACROSS.first if first else self.crossing
        joint = bits.bit_count()
        tight = (bits & ACROSS.tight).bit_count()
        return tight, joint - tight, joint

    def complete(self, mask: int) -> bool:
        """Require the indicated interior observations and both tight crossings."""
        return (
            self.crossing & ACROSS.tight == ACROSS.tight
            and self.interior & mask == mask
        )


def observations(work: Path) -> Iterator[Observation]:
    """Read the two observation sets in parallel."""
    for (a,), (b,) in zip(
        read(WIDE, work / "cross.cells"), read(WORD, work / "orders.cells"), strict=True
    ):
        yield Observation(a, b)


def assignments(work: Path) -> Iterator[tuple[Case, tuple[Observation, ...]]]:
    """Keep the alternative writers and any author together for each opening."""
    rows = observations(work)
    for fields in read(META, work / "groups"):
        case = Case(*fields)
        yield case, tuple(next(rows) for _ in range(case.n()))
    if next(rows, None) is not None:
        raise ValueError("Unassigned evidence")


class Count:
    """Compare support, optionally orienting each trial by author agreement."""

    def __init__(self) -> None:
        """Count ties and both directions explicitly."""
        self.n = self.forward = 0
        self.wins = [0] * 3
        self.losses = [0] * 3

    def add(self, own: Scores, other: Scores, *, forward: bool = True) -> None:
        """Put the preferred candidate first in agreement comparisons."""
        self.n += 1
        self.forward += forward
        if not forward:
            own, other = other, own
        for i, (a, b) in enumerate(zip(own, other, strict=True)):
            self.wins[i] += a > b
            self.losses[i] += a < b

    def show(self, writer: str, label: str, metric: str) -> None:
        """Display counts and how the two possible reference assignments divide."""
        print(
            writer,
            label,
            metric,
            self.n,
            self.forward,
            self.n - self.forward,
            *(
                f"{w}/{self.n - w - loss}/{loss}"
                for w, loss in zip(self.wins, self.losses, strict=True)
            ),
        )


def panels(
    question: Case, *, tight: bool, first: bool, internal: bool
) -> Iterator[str]:
    """Keep every qualifying comparison and the prescribed restrictions."""
    yield "all"
    if question.short:
        yield "short"
    if question.sparse:
        yield "sparse"
    if question.novel:
        yield "new"
        if question.short and tight:
            yield "short_new_tight"
    if tight:
        yield "tight"
        if not first and internal:
            yield "tight_inside"
    if first and question.lexical:
        yield "lexical"
        if tight:
            yield "lexical_tight"


def author_panels(question: Case, rows: tuple[Observation, ...]) -> Iterator[str]:
    """Hold the author and the two rivals fixed for every comparison."""
    yield "all"
    tight = all(row.complete(0) for row in rows)
    if tight:
        yield "tight"
        if all(row.complete(INSIDE.tight) for row in rows):
            yield "tight_inside"
    if question.novel:
        yield "new"
        if tight:
            yield "new_tight"


class Comparison:
    """Record distinct evidence about two writers and the reference as rival."""

    def __init__(self) -> None:
        """Keep separate counters by panel and evaluation question."""
        self.rows: dict[tuple[str, str], Count] = defaultdict(Count)

    def writers(
        self, question: Case, rows: tuple[Observation, ...], *, first: bool
    ) -> None:
        """Record overall preferences and agreement on discriminating replies."""
        a, b = rows[:2]
        own, other = a.scores(first=first), b.scores(first=first)
        inside = a.interior == b.interior == LOCAL
        tight = own[0] == other[0] == (1 if first else 2)
        for label in panels(question, tight=tight, first=first, internal=inside):
            group = ("first_" if first else "whole_") + label
            self.rows[(group, "preference")].add(own, other)
            if first:
                if bool(question.own) != bool(question.other):
                    self.rows[(group, "word")].add(
                        own, other, forward=bool(question.own)
                    )
            else:
                if question.own != question.other:
                    self.rows[(group, "prefix")].add(
                        own, other, forward=question.own > question.other
                    )
                if max(question.own, question.other) == 6:
                    self.rows[(group, "exact")].add(
                        own, other, forward=question.own == 6
                    )

    def record(self, question: Case, rows: tuple[Observation, ...]) -> None:
        """Add direct comparisons only where all required observations are present."""
        if question.first:
            self.writers(question, rows, first=True)
        if question.full:
            self.writers(question, rows, first=False)
        if question.comparison:
            e, f, a = (q.scores(first=False) for q in rows)
            for label in author_panels(question, rows):
                self.rows[("author_" + label, "vs_reply")].add(a, e)
                self.rows[("author_" + label, "vs_fallback")].add(a, f)

    def show(self, writer: str) -> None:
        """Print all nonempty panels in stable order."""
        for (panel, metric), counts in sorted(self.rows.items()):
            counts.show(writer, panel, metric)


def report(work: Path, names: list[str]) -> None:
    """Separate ledgers, retaining the same methods on each set of choices."""
    results = [Comparison() for _ in names]
    for question, rows in assignments(work):
        results[question.method].record(question, rows)
    print("ledger panel question n forward reversed contiguous gapped all")
    for writer, summary in zip(names, results, strict=True):
        summary.show(writer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    base = ROOT / "prose"
    names = [source.name for source, _ in sources(base, args.split)]
    report(base / "overlap" / "replies" / "joint" / args.split, names)
