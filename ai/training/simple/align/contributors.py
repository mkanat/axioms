"""Break down the measured agreement on count-matched pairs into the actual exchanges."""

from __future__ import annotations

import argparse
import csv
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.simple.align import exchange, prepare

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Term = tuple[int, int, int]
type Dictionary = dict[str, int]
type Lexicon = list[tuple[str, str]]
type Breakdown = dict[Term, tuple[int, float]]


def terms(raw: str, code: Dictionary) -> tuple[int, set[Term]]:
    """Independently reconstruct the active positions from the original visible text."""
    positions: dict[int, int] = {}
    for i, word in enumerate(raw.rstrip("\n").split(" ", prepare.MAX)[: prepare.MAX]):
        if item := code.get(word.casefold()):
            positions.setdefault(item, i)
    found = {(x, 0, 0) for x in positions}
    for x, y in itertools.combinations(sorted(positions), 2):
        d = positions[y] - positions[x]
        if abs(d) <= 3:
            found.add((x, y, d))
    return len(positions), found


@dataclass(slots=True)
class Block:
    """Term counts in one title cohort with both inventory sizes fixed."""

    n: int = 0
    en: Counter[Term] = field(default_factory=Counter)
    simple: Counter[Term] = field(default_factory=Counter)
    true: Counter[Term] = field(default_factory=Counter)

    def add(self, left: set[Term], right: set[Term]) -> None:
        """Track the actual joint evidence and the two separate margins."""
        self.n += 1
        self.en.update(left)
        self.simple.update(right)
        self.true.update(left & right)

    def combine(self, table: Breakdown) -> None:
        """Add each relationship's share of the count-matched expectation."""
        if self.n <= 1:
            return
        for item in self.en.keys() & self.simple.keys():
            actual, expected = table.get(item, (0, 0.0))
            matches = self.true[item]
            cross = self.en[item] * self.simple[item] - matches
            table[item] = actual + matches, expected + cross / (self.n - 1)


def read(part: str, data: Path, links: Lexicon) -> Breakdown:
    """Compute every term's contribution on current pairs after selection."""
    ordinary = {x: i for i, (x, _) in enumerate(links) if i}
    simple = {y: i for i, (_, y) in enumerate(links) if i}
    if ordinary.keys() & simple.keys():
        raise ValueError("Expected disjoint spelling sets")
    groups: defaultdict[tuple[str, int, int], Block] = defaultdict(Block)
    for cohort in prepare.COHORTS:
        base = data if cohort == "same" else data / "different"
        with (
            (base / f"{part}.en.txt").open(encoding="utf-8") as a,
            (base / f"{part}.simple.txt").open(encoding="utf-8") as b,
        ):
            for x, y in zip(a, b, strict=True):
                n, left = terms(x, ordinary)
                m, right = terms(y, simple)
                groups[(cohort, n, m)].add(left, right)
    table: Breakdown = {}
    for block in groups.values():
        block.combine(table)
    return table


def rows(table: Breakdown, links: Lexicon, mode: str) -> Iterator[list[object]]:
    """Put the largest positive excesses first within each class of observation."""

    def order(key: Term) -> tuple[bool, float, Term]:
        actual, expected = table[key]
        return bool(key[1]), expected - actual, key

    for x, y, d in sorted(table, key=order):
        observed, wanted = table[(x, y, d)]
        yield [
            mode,
            "word" if not y else "signed",
            *links[x],
            *links[y],
            d,
            observed,
            round(wanted, 8),
            round(observed - wanted, 8),
        ]


def compare(folder: Path, mode: str, table: Breakdown) -> None:
    """Check that counting in the original prose reproduces both aggregate totals."""
    with (folder / "coincidence.tsv").open(encoding="utf-8") as f:
        expected = [
            r
            for r in csv.DictReader(f, delimiter="\t")
            if r["control"] == "counts"
            and r["projection"] == "visible"
            and r["table"] == mode
        ]
    for kind in ("word", "signed"):
        records = [r for r in expected if r["rule"] == kind]
        data = [v for k, v in table.items() if bool(k[1]) == (kind == "signed")]
        if sum(x for x, _ in data) != sum(int(r["observations"]) for r in records):
            raise ValueError("Contribution total differs")
        if (
            abs(sum(y for _, y in data) - sum(float(r["expected"]) for r in records))
            > 1e-6
        ):
            raise ValueError("Wrong-pair expectation differs")


def run(part: str, data: Path = prepare.DATA, work: Path = prepare.WORK) -> None:
    """Publish the verified per-exchange contributions to aggregate co-placement."""
    folder = work / part
    words = exchange.words(folder)
    with (folder / "contributors.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "table",
                "rule",
                "ordinary",
                "simple",
                "ordinary_other",
                "simple_other",
                "delta",
                "observed",
                "expected",
                "excess",
            ]
        )
        for mode in ("direct", "twice"):
            links: Lexicon = [("-", "-")]
            with (folder / "restricted" / mode).open(encoding="ascii") as src:
                for row in src:
                    x, y = map(int, row.split())
                    links.append((words[x], words[y]))
            table = read(part, data, links)
            compare(folder, mode, table)
            w.writerows(rows(table, links, mode))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS[1:])
    run(parser.parse_args().part)
