"""Recover which rows follow which other rows by comparing two assignments."""

from __future__ import annotations

import argparse
import operator
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import groupby, islice, product
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
JOINS = ((0, 1), (2, 3), (0, 3), (2, 1))
SIGNS = (1, 1, -1, -1)
VIEWS = ("flat", "row", "nested", "shuffled")
WIDTHS = ("edges", "full")
SLOTS = (0, 1, 2, -3, -2, -1)
type Key = tuple[str, str, int]
type Diagram = tuple[int, int, int]


@dataclass(frozen=True)
class Row:
    """Document, line and local token index together identify an occurrence."""

    doc: str
    line: int
    tokens: tuple[str, ...]
    labels: tuple[int, ...]

    def masses(self, width: str) -> set[str]:
        """Keep one copy of each visible Mass."""
        if width == "full":
            return set(self.tokens)
        return {self.tokens[i] for i in SLOTS}


@dataclass
class Counts:
    """Opportunities and vocabulary from all input rows."""

    docs: int = 0
    rows: int = 0
    windows: int = 0
    used: int = 0
    vocab: set[str] = field(default_factory=set, repr=False)


def trials(source: str, split: str, counts: Counts) -> Iterator[list[Row]]:
    """Slide within contiguous document IDs. Reuse the same labels across windows."""
    base = ROOT / source / split
    rng = Random(59 + ("train", "dev", "test").index(split))  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    with (
        base.with_suffix(".txt").open() as lines,
        base.with_suffix(".ids").open() as ids,
    ):
        groups = groupby(zip(ids, lines, strict=True), key=operator.itemgetter(0))
        for doc, group in islice(
            groups, 1000 if split == "train" and source == "wiki" else None
        ):
            counts.docs += 1
            rows = []
            for _, line in group:
                counts.rows += 1
                tokens = tuple(line.casefold().split())
                counts.vocab.update(tokens)
                rows.append(
                    Row(
                        doc.strip(), counts.rows, tokens, tuple(rng.sample(range(6), 6))
                    )
                )
            for i in range(len(rows) - 5):
                counts.windows += 1
                shown = [rows[i + j] for j in (0, 1, 4, 5)]
                if all(len(row.tokens) >= 6 for row in shown):
                    counts.used += 1
                    yield shown


def keys(left: Row, right: Row, i: int, j: int) -> tuple[Key, ...]:
    """Order matches VIEWS. Use exact distance across the hypothesized join."""
    x, y = SLOTS[i], SLOTS[j]
    a, b = left.tokens[x], right.tokens[y]
    d = len(left.tokens) + y % len(right.tokens) - x % len(left.tokens)
    return (
        (a, b, d),
        (a, b, 0),
        (a, b, 6 * i + j),
        (a, b, 6 * left.labels[i] + right.labels[j]),
    )


def diagrams(sets: list[set[str]]) -> Iterator[Diagram]:
    """Every Mass in a join's equality matrix contributes at most once."""
    frequency = Counter(x for row in sets for x in row)
    for a, b in JOINS:
        hist = Counter(frequency[x] for x in sets[a] & sets[b])
        yield hist[2], hist[3], hist[4]


@dataclass
class Contrast[K]:
    """Keep observations and crossed controls in separate tables."""

    near: Counter[K] = field(default_factory=Counter)
    far: Counter[K] = field(default_factory=Counter)

    def record(self, k: K, sign: int) -> None:
        """Count each join in its own class."""
        table = self.near if sign > 0 else self.far
        table[k] += 1

    def lookup(self, k: K) -> Fraction | None:
        """Give missing observations their own state."""
        p, n = self.near[k], self.far[k]
        return Fraction(p - n, p + n) if p + n else None


@dataclass
class Relations:
    """Three alternative ways of recognizing a repeated row relationship."""

    total: Contrast[int] = field(default_factory=Contrast)
    diagram: Contrast[Diagram] = field(default_factory=Contrast)
    noise: Contrast[Diagram] = field(default_factory=Contrast)

    def observe(self, sets: list[set[str]], order: list[int]) -> None:
        """Keep the role shuffle separate from observed joins."""
        for sign, key, noise in zip(
            SIGNS, diagrams(sets), diagrams([sets[i] for i in order]), strict=True
        ):
            self.total.record(sum(key), sign)
            self.diagram.record(key, sign)
            self.noise.record(noise, sign)

    def margins(self, sets: list[set[str]], hits: Counter[str]) -> dict[str, Fraction]:
        """Test the cancellation identity on each trial."""
        result: Counter[str] = Counter()
        weights: dict[str, Fraction] = defaultdict(Fraction)
        for sign, key in zip(SIGNS, diagrams(sets), strict=True):
            result["shared"] += sign * sum(key)
            result["only_two"] += sign * key[0]
            for name, v in (
                ("total", self.total.lookup(sum(key))),
                ("diagram", self.diagram.lookup(key)),
                ("noise", self.noise.lookup(key)),
            ):
                if v is not None:
                    hits[name] += 1
                    weights[name] += sign * v
        if result["shared"] != result["only_two"]:
            raise ArithmeticError("row marginal did not cancel")
        return {
            "shared": Fraction(result["shared"]),
            **{k: weights[k] for k in ("total", "diagram", "noise")},
        }


@dataclass
class Tables:
    """Cross-row pairs and row comparisons derived from the same inputs."""

    pairs: list[Contrast[Key]] = field(
        default_factory=lambda: [Contrast() for _ in VIEWS]
    )
    relations: dict[str, Relations] = field(
        default_factory=lambda: {w: Relations() for w in WIDTHS}
    )

    def observe(self, rows: list[Row], order: list[int]) -> None:
        """Process every offered join and slot pair."""
        for sign, (a, b) in zip(SIGNS, JOINS, strict=True):
            for i, j in product(range(6), repeat=2):
                for table, k in zip(
                    self.pairs, keys(rows[a], rows[b], i, j), strict=True
                ):
                    table.record(k, sign)
        for width, rel in self.relations.items():
            rel.observe([row.masses(width) for row in rows], order)

    def margins(
        self, rows: list[Row], hits: Counter[str]
    ) -> tuple[dict[str, Fraction], dict[str, Fraction]]:
        """Restrict common margins to slots with all 16 lookups supported."""
        overall = [Fraction() for _ in VIEWS]
        common = overall.copy()
        for i, j in product(range(6), repeat=2):
            delta = [Fraction() for _ in VIEWS]
            complete = True
            for sign, (a, b) in zip(SIGNS, JOINS, strict=True):
                for h, k in enumerate(keys(rows[a], rows[b], i, j)):
                    v = self.pairs[h].lookup(k)
                    if v is None:
                        complete = False
                    else:
                        hits[VIEWS[h]] += 1
                        delta[h] += sign * v
            for h, v in enumerate(delta):
                overall[h] += v
                if complete:
                    common[h] += v
            hits["common"] += int(complete)
        return dict(zip(VIEWS, overall, strict=True)), dict(
            zip(VIEWS, common, strict=True)
        )


@dataclass
class Report:
    """Paired directions relative to the first method of each group."""

    scores: dict[str, Counter[int]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    changes: dict[str, Counter[int]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    docs: dict[str, Counter[str]] = field(default_factory=lambda: defaultdict(Counter))

    def add(self, doc: str, margins: dict[str, Fraction]) -> None:
        """Pair all decisions on this trial."""
        decisions = {name: (v > 0) - (v < 0) for name, v in margins.items()}
        base = next(iter(decisions.values()))
        for name, v in decisions.items():
            self.scores[name][v] += 1
            self.changes[name][v - base] += 1
            self.docs[name][doc] += v - base

    def show(self, label: str) -> None:
        """Include improved and worsened documents."""
        print(label, "method win tie loss pct changes(+2,+1,-1,-2) docs(+/=/-)")
        for name, c in self.scores.items():
            delta = self.changes[name]
            docs = Counter((v > 0) - (v < 0) for v in self.docs[name].values())
            print(
                name,
                c[1],
                c[0],
                c[-1],
                f"{50 * (2 * c[1] + c[0]) / c.total():.2f}",
                *(delta[d] for d in (2, 1, -1, -2)),
                docs[1],
                docs[0],
                docs[-1],
            )


def shared(sets: list[set[str]]) -> Fraction:
    """Compare direct intersections with both pairings."""
    return Fraction(
        sum(s * len(sets[a] & sets[b]) for s, (a, b) in zip(SIGNS, JOINS, strict=True))
    )


def run(source: str, split: str) -> None:
    """Build tables from training only and score one split."""
    train = Counts()
    tables = Tables()
    rng = Random(83)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    for rows in trials(source, "train", train):
        tables.observe(rows, rng.sample(range(4), 4))
    print(source, "train", train, len(train.vocab))
    for width, rel in tables.relations.items():
        print(
            width,
            "training shared near, crossed",
            *(
                sum(k * n for k, n in table.items())
                for table in (rel.total.near, rel.total.far)
            ),
        )
    counts = Counts()
    hits: dict[str, Counter[str]] = defaultdict(Counter)
    reports: dict[str, Report] = defaultdict(Report)
    for rows in trials(source, split, counts):
        doc = rows[0].doc
        overall, common = tables.margins(rows, hits["pairs"])
        reports["overall"].add(doc, overall)
        reports["common"].add(doc, common)
        breadth: dict[str, Fraction] = {}
        for width, rel in tables.relations.items():
            sets = [row.masses(width) for row in rows]
            values = rel.margins(sets, hits[width])
            reports[width].add(doc, values)
            breadth[width] = values["shared"]
            if width == "edges":
                reports["edges-vs-flat"].add(doc, {"flat": overall["flat"], **values})
            if any((sets[a] & sets[b]) - train.vocab for a, b in JOINS):
                seen = shared([m & train.vocab for m in sets])
                unseen = shared([m - train.vocab for m in sets])
                values.update(seen=seen, unseen=unseen)
                reports[width + "-unseen"].add(doc, values)
        k = min(len(row.tokens) for row in rows)
        breadth["balanced"] = shared(
            [
                {row.tokens[i * (len(row.tokens) - 1) // (k - 1)] for i in range(k)}
                for row in rows
            ]
        )
        reports["breadth"].add(doc, breadth)
    print(source, split, counts, len(counts.vocab))
    for label, hit in hits.items():
        print(label, "hits", sorted(hit.items()))
    for label, report in reports.items():
        report.show(label)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    for corpus in ("brown", "wiki"):
        run(corpus, args.split)
