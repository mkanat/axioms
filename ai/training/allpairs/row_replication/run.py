"""Transfer incidence counts for row pairs between larger corpora."""

from __future__ import annotations

import argparse
import json
import operator
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, groupby, islice
from random import Random
from typing import TYPE_CHECKING

from ai.training.allpairs.levels.run import (
    JOINS,
    ROOT,
    SIGNS,
    SLOTS,
    WIDTHS,
    Relations,
    Report,
    diagrams,
    shared,
)
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.allpairs.levels.run import Diagram

WORK = ROOT / "allpairs" / "row_replication"
SOURCES = ("wiki", "pg19")


@dataclass
class Row:
    """Keep occurrence order for thinning and unique Masses for matching."""

    tokens: list[str]
    edges: set[str]
    full: set[str]

    @classmethod
    def make(cls, line: str) -> Row:
        """Skip edge construction for rows that cannot be supplied."""
        tokens = line.casefold().split()
        return cls(
            tokens,
            {tokens[i] for i in SLOTS} if len(tokens) >= 6 else set(),
            set(tokens),
        )

    def spaced(self, k: int) -> set[str]:
        """Take a fixed number of evenly spaced positions including endpoints."""
        return {self.tokens[i * (len(self.tokens) - 1) // (k - 1)] for i in range(k)}


def windows(source: str, split: str) -> Iterator[tuple[str, int, list[Row]]]:
    """Select whole documents and emit the same windows as levels."""
    stem = ROOT / source / split
    screen = excluded(split) if source == "pg19" and split != "train" else set()
    cap = 1200 if source == "pg19" and split == "train" else None
    stats: Counter[str] = Counter()
    with (
        stem.with_suffix(".txt").open() as text,
        stem.with_suffix(".ids").open() as ids,
    ):
        groups = groupby(zip(ids, text, strict=True), key=operator.itemgetter(0))
        for name, group in islice(groups, cap):
            doc = name.strip()
            if doc in screen:
                stats["excluded"] += 1
                continue
            stats["included"] += 1
            rows = [Row.make(line) for _, line in group]
            stats["tokens"] += sum(len(row.tokens) for row in rows)
            stats["rows"] += len(rows)
            stats["windows"] += max(len(rows) - 5, 0)
            start = stats["eligible"]
            for i in range(len(rows) - 5):
                shown = [rows[i + j] for j in (0, 1, 4, 5)]
                if all(row.edges for row in shown):
                    stats["eligible"] += 1
                    yield doc, i, shown
            stats["contributing"] += int(stats["eligible"] > start)
    print(source, split, sorted(stats.items()))


def matrix(sets: list[set[str]]) -> dict[tuple[int, int], Diagram]:
    """Prepare the six unordered pairs once, including both alternative matchings."""
    result = {}
    four = len(sets[0] & sets[1] & sets[2] & sets[3])
    for a, b in combinations(range(4), 2):
        common = sets[a] & sets[b]
        i, j = {0, 1, 2, 3} - {a, b}
        three = len(common & sets[i]) + len(common & sets[j]) - 2 * four
        result[(a, b)] = result[(b, a)] = (len(common) - three - four, three, four)
    return result


def observe(rel: Relations, sets: list[set[str]], order: list[int]) -> None:
    """Store true and shuffled assignments in separate tables."""
    values = matrix(sets)
    for sign, (a, b) in zip(SIGNS, JOINS, strict=True):
        k = values[(a, b)]
        rel.total.record(sum(k), sign)
        rel.diagram.record(k, sign)
        rel.noise.record(values[(order[a], order[b])], sign)


def train(source: str) -> None:
    """Keep only aggregated counts in scratch files."""
    WORK.mkdir(parents=True, exist_ok=True)
    tables = {width: Relations() for width in WIDTHS}
    rng = Random(83)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    for _, _, rows in windows(source, "train"):
        order = rng.sample(range(4), 4)
        observe(tables["edges"], [row.edges for row in rows], order)
        observe(tables["full"], [row.full for row in rows], order)
    for width, rel in tables.items():
        payload = [
            (
                *key,
                rel.diagram.near[key],
                rel.diagram.far[key],
                rel.noise.near[key],
                rel.noise.far[key],
            )
            for key in sorted(
                rel.diagram.near.keys()
                | rel.diagram.far.keys()
                | rel.noise.near.keys()
                | rel.noise.far.keys()
            )
        ]
        sums = [
            sum(k * n for k, n in table.items())
            for table in (rel.total.near, rel.total.far)
        ]
        print(
            source,
            width,
            "training distinct triples",
            len(rel.diagram.near.keys() | rel.diagram.far.keys()),
            "shared near and crossed",
            *sums,
        )
        (WORK / f"{source}-{width}.json").write_text(json.dumps(payload))


def read(source: str, width: str) -> Relations:
    """Rebuild total and triple counts from the same observations."""
    rel = Relations()
    payload: list[list[int]] = json.loads((WORK / f"{source}-{width}.json").read_text())
    for x, y, z, p, n, u, v in payload:
        k = x, y, z
        rel.diagram.near[k] = p
        rel.diagram.far[k] = n
        rel.noise.near[k] = u
        rel.noise.far[k] = v
        rel.total.near[sum(k)] += p
        rel.total.far[sum(k)] += n
    return rel


@dataclass
class Results:
    """Record paired margins and keep each document available for macro figures."""

    report: Report = field(default_factory=Report)
    sizes: Counter[str] = field(default_factory=Counter)
    base: Counter[str] = field(default_factory=Counter)
    hits: Counter[str] = field(default_factory=Counter)

    def add(self, doc: str, values: dict[str, Fraction], hits: Counter[str]) -> None:
        """Use shared full rows as reference throughout."""
        self.sizes[doc] += 1
        first = values["full"]
        self.base[doc] += (first > 0) - (first < 0)
        self.report.add(doc, values)
        self.hits.update(hits)

    def show(self, label: str) -> None:
        """Measure weight concentration without treating windows as independent."""
        n = self.sizes.total()
        eff = n * n / sum(k * k for k in self.sizes.values())
        print(
            label,
            "trials",
            n,
            "documents",
            len(self.sizes),
            "weight equivalent",
            f"{eff:.2f}",
            "largest",
            max(self.sizes.values()),
        )
        print("coverage out of", 4 * n, sorted(self.hits.items()))
        self.report.show(label)
        macro = {}
        for method, delta in self.report.docs.items():
            scaled = sum(
                (self.base[doc] + delta[doc]) / size for doc, size in self.sizes.items()
            )
            macro[method] = round(50 * (1 + scaled / len(self.sizes)), 3)
        print("macro", macro)


def scores(
    sets: list[set[str]], own: Relations, other: Relations
) -> tuple[dict[str, Fraction], Counter[str]]:
    """Match the reference effects and add the other domain's triple contrast."""
    hits: Counter[str] = Counter()
    values = own.margins(sets, hits)
    cross = Fraction()
    for sign, key in zip(SIGNS, diagrams(sets), strict=True):
        v = other.diagram.lookup(key)
        if v is not None:
            cross += sign * v
            hits["cross"] += 1
    values["cross"] = cross
    return values, hits


def evaluate(source: str, split: str) -> None:
    """Use each window once, and additionally count a disjoint subset."""
    other = next(s for s in SOURCES if s != source)
    tables = {w: (read(source, w), read(other, w)) for w in WIDTHS}
    all_rows = Results()
    disjoint = Results()
    for doc, i, rows in windows(source, split):
        values, hits = scores([row.full for row in rows], *tables["full"])
        edges, edge_hits = scores([row.edges for row in rows], *tables["edges"])
        k = min(len(row.tokens) for row in rows)
        balanced = shared([row.spaced(k) for row in rows])
        combined = {
            "full": values.pop("shared"),
            **values,
            "balanced": balanced,
            **{"edge-" + name: v for name, v in edges.items()},
        }
        hits.update({"edge-" + name: v for name, v in edge_hits.items()})
        all_rows.add(doc, combined, hits)
        if i % 6 == 0:
            disjoint.add(doc, combined, hits)
    all_rows.show("all")
    disjoint.show("disjoint")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=SOURCES)
    parser.add_argument("split", choices=("train", "dev", "test"))
    args = parser.parse_args()
    if args.split == "train":
        train(args.source)
    else:
        evaluate(args.source, args.split)
