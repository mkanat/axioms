"""Evaluate frozen choices against independent lexical and destination evidence."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby, product
from operator import itemgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.entries.markup.scan import read
from ai.training.revisions.meaning.evidence import SIZES, ballots, methods
from ai.training.revisions.meaning.exposure import Exposure
from ai.training.revisions.meaning.labels import (
    Destinations,
    Dictionary,
    direct,
    resolved,
    terms,
)
from ai.training.revisions.meaning.positions import DATA, DISTINCT, MANY, UNEQUAL

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.evidence import Numbers

type Judge = Dictionary | Destinations
type Cell = tuple[str, int]


class Offer(NamedTuple):
    """The observations behind one possible partner."""

    y: int
    flags: int
    scores: Numbers


@dataclass(slots=True)
class Exam:
    """Primary and, for the destination test, previous independent labels."""

    judge: Judge
    prior: Destinations | None = None

    def fresh(self, x: int, y: int) -> bool:
        """Check whether a comparison could have been scored in development."""
        return self.prior is not None and self.prior.label(x, y) is None

    def confirmation(self, x: int, p: Offer, q: Offer) -> Iterator[str]:
        """Measure replication in independent references or original dictionary markup."""
        if isinstance(self.judge, Dictionary):
            if self.judge.confirmed(x, p.y, q.y):
                yield "literal"
            if self.judge.same_source(x, p.y, q.y):
                yield "one_sense"
                if self.judge.one_definition(x, p.y, q.y):
                    yield "one_definition"
        else:
            if self.judge.multiple(x, p.y, q.y):
                yield "replicated"
            if self.fresh(x, p.y) and self.fresh(x, q.y):
                yield "fresh"

    def slices(self, x: int, p: Offer, q: Offer) -> Iterator[str]:
        """Preserve common support for every method in each group."""
        yield "all"
        if p.flags & q.flags & DISTINCT:
            yield "strict"
        if (p.flags | q.flags) & MANY:
            yield "collection"
        if p.flags & q.flags & UNEQUAL:
            yield "unequal"
        if p.scores[0] == q.scores[0]:
            yield "same_support"
        if p.scores[0] >= 2 and q.scores[0] >= 2:
            yield "repeated"
        if p.scores[-4] and q.scores[-4]:
            yield "both_neighbors"
        yield from exposure(p, q)
        yield from self.confirmation(x, p, q)


def exposure(p: Offer, q: Offer) -> Iterator[str]:
    """Match partner prevalence and evidence from ordinary positions."""
    lo, hi = sorted((p.scores[-7], q.scores[-7]))
    if lo >= 64:
        yield "full_samples"
    if lo and hi <= 2 * lo:
        yield "freq2"
        if p.flags & q.flags & DISTINCT:
            yield "strict_freq2"
        a, b = sorted((p.scores[-6], q.scores[-6]))
        if a and b <= 2 * a:
            yield "freq_signed2"


def open_choices(folder: Path, role: str, exam: Exam) -> str:
    """Count approvals and explicit contrary evidence among all unique leaders."""
    rows: dict[Cell, Counter[str]] = defaultdict(Counter)
    for x, subset, degree, options in ballots(folder, role, "choices"):
        group = "strict" if subset else "broad"
        for i, y in enumerate(options):
            label = exam.judge.label(x, y) if y else None
            for s in (group, group + "_multiple") if degree >= 2 else (group,):
                counts = rows[(s, i)]
                counts["total"] += 1
                if not y:
                    continue
                counts["answered"] += 1
                if label is None:
                    continue
                counts["covered"] += 1
                counts["yes"] += label
                if exam.fresh(x, y):
                    counts["fresh"] += 1
                    counts["fresh_yes"] += label
    names = methods(role)
    out = ["group method total answered covered yes no fresh fresh_yes"]
    for (scope, i), c in sorted(rows.items()):
        out.append(
            f"{scope} {names[i]} {c['total']} {c['answered']} {c['covered']} {c['yes']} {c['covered'] - c['yes']} {c['fresh']} {c['fresh_yes']}"
        )
    return "\n".join(out) + "\n"


@dataclass(slots=True)
class Totals:
    """Averaging first over a head's choices and then over heads."""

    heads: int = 0
    n: int = 0
    wins: int = 0
    ties: int = 0
    average: float = 0
    up: int = 0
    down: int = 0

    def add(self, counts: Counter[int], base: int) -> None:
        """Keep the raw denominator and the equally weighted head result."""
        size = counts.total()
        self.heads += 1
        self.n += size
        self.wins += counts[1]
        self.ties += counts[0]
        half_points = counts[1] * 2 + counts[0]
        self.average += half_points / (2 * size)
        self.up += half_points > base
        self.down += half_points < base


class Match(NamedTuple):
    """Two credited partners of one word, one confirming and one contrary."""

    x: int
    p: Offer
    q: Offer

    def order(self) -> bytes:
        """Draw a disjoint panel in order independent of the correct direction."""
        a, b = sorted((self.p.y, self.q.y))
        return sha256(f"replacement/{self.x}/{a}/{b}".encode()).digest()


def pairs(folder: Path, role: str, judge: Judge) -> Iterator[Match]:
    """Compare every positive and negative labeling under the same starting term."""
    by_head = groupby(ballots(folder, role, "scores"), key=itemgetter(0))
    for x, candidates in by_head:
        pos: list[Offer] = []
        neg: list[Offer] = []
        for _, y, flags, counts in candidates:
            result = judge.label(x, y)
            if result is not None:
                (pos if result else neg).append(Offer(y, flags, counts))
        for p, q in product(pos, neg):
            if isinstance(judge, Destinations) and not judge.distinct_pages(
                x, p.y, q.y
            ):
                continue
            yield Match(x, p, q)


def disjoint(rows: list[Match]) -> Iterator[Match]:
    """Use no spelling twice on a smaller panel."""
    used: set[int] = set()
    for m in sorted(rows, key=Match.order):
        words = (m.x, m.p.y, m.q.y)
        if used.isdisjoint(words):
            used.update(words)
            yield m


def comparisons(folder: Path, role: str, exam: Exam) -> str:
    """Retain wins, losses and ties for each method on all applicable heads."""
    names = methods(role)
    exposure_checks = Exposure(folder, role)
    signed = names.index("signed")
    totals: dict[Cell, Totals] = defaultdict(Totals)
    rows = list(pairs(folder, role, exam.judge))
    distinct = set(disjoint(rows))
    for _, head in groupby(rows, key=lambda m: m.x):
        counts: dict[Cell, Counter[int]] = defaultdict(Counter)
        for match in head:
            groups = list(exam.slices(*match))
            groups.extend(exposure_checks.slices(*match))
            if match in distinct:
                groups.append("disjoint")
            for i, (a, b) in enumerate(
                zip(match.p.scores, match.q.scores, strict=True)
            ):
                sign = (a > b) - (b > a)
                for group in groups:
                    counts[(group, i)][sign] += 1
        for key, row in counts.items():
            control = counts[(key[0], signed)]
            totals[key].add(row, control[1] * 2 + control[0])
    out = [
        "group method heads comparisons wins ties losses per_head_pct up_vs_signed down_vs_signed"
    ]
    for (scope, i), r in sorted(totals.items()):
        out.append(
            f"{scope} {names[i]} {r.heads} {r.n} {r.wins} {r.ties} {r.n - r.wins - r.ties} {100 * r.average / r.heads:.4f} {r.up} {r.down}"
        )
    return "\n".join(out) + "\n"


def run(source: str) -> None:
    """Apply the same frozen forecasts to lexical or editorial evidence."""
    folder = DATA / "train"
    if source == "dictionary":
        names = terms(folder)
        judge = Dictionary(names, direct())
        judge.markers(names, read())
        print(judge.counts)
        exam = Exam(judge)
    else:
        prior = resolved(DATA / "dev.displays") if source == "test" else None
        exam = Exam(resolved(DATA / (source + ".displays")), prior)
    for role in SIZES:
        for label, method in (("open", open_choices), ("choices", comparisons)):
            text = method(folder, role, exam)
            (DATA / f"{source}.{role}.{label}").write_text(text, encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("dictionary", "dev", "test"))
    run(parser.parse_args().source)
