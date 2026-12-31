"""Measure novelty on what was actually written, including wrong proposals."""

from __future__ import annotations

import argparse
import mmap
import sys
from array import array
from collections import defaultdict
from dataclasses import dataclass, field
from functools import cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.single.checks.evidence import ARTICLES, Materials
from ai.training.recurrence.single.checks.literal import WORK, Search
from ai.training.recurrence.single.checks.verify import switch

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.recurrence.single.checks.literal import Words


class Case(NamedTuple):
    """Keep switches at which at least one winner marks a return of X."""

    row: int
    clear: bool
    truth: Words
    move: Words
    after: Words


def collect(source: Materials) -> tuple[list[Case], set[Words]]:
    """Literal proposals without an inserted X are already witnessed by their donor."""
    records = []
    queries = set()
    for t in source.turns():
        d = t.aligned
        if d is None or not switch(t, d) or min(d.site.delay, d.literal.delay) >= 6:
            continue
        a, b = d.site.changed, d.literal.changed
        records.append(Case(t.page.number, t.page.clear, t.truth, a, b))
        for z in (a, b):
            if 0 not in z:
                queries.add(z)
    return records, queries


def locate(folder: Path, words: list[str], pending: set[Words]) -> dict[Words, int]:
    """Start at a sparse triple and verify both sides of each proposal."""
    selected = {words[k]: k for z in pending for k in z}
    with (folder / "words").open(encoding="utf-8") as f:
        ids = {
            selected[w]: i for i, s in enumerate(f) if (w := s.rstrip("\n")) in selected
        }
    study = Search(folder)
    for data in (study.text, study.positions):
        mapping = data.obj
        if isinstance(mapping, mmap.mmap) and hasattr(mapping, "madvise"):
            mapping.madvise(mmap.MADV_RANDOM)

    @cache
    def lookup(triple: Words) -> tuple[int, int]:
        n, lo, _ = study.band(triple, 2)
        return n, lo

    def witness(seq: Words) -> int | None:
        # Stop searching for a sparser projection once the remaining sites
        # can be checked directly. All candidates must still match in full.
        bands = []
        bounds = study.counts
        ends = sorted(range(2, 6), key=lambda i: bounds[seq[i] + 1] - bounds[seq[i]])
        for i in ends:
            n, lo = lookup(seq[i - 2 : i + 1])
            bands.append((n, lo, i))
            if n <= 32:
                break
        n, lo, i = min(bands)
        key = array("I", seq)
        for p in study.positions[lo : lo + n]:
            start = p - i
            if start >= 2 and study.text[start : start + 6] == key:
                return start
        return None

    found = {}
    for key in sorted(pending):
        if all(w in ids for w in key):
            seq = tuple(ids[w] for w in key)
            p = witness(seq)
            if p is not None:
                found[key] = p
    return found


def absent(source: Materials, queries: set[Words]) -> set[Words]:
    """Cross-check common queries with the earlier independent sequential search."""
    locations: dict[Words, tuple[int, int]] = {}
    for number in range(4):
        hits = locate(
            ARTICLES / f"index/{number:02}", source.words, queries - locations.keys()
        )
        locations.update({z: (number, p) for z, p in hits.items()})
        print(
            source.split,
            "through index",
            number,
            len(locations),
            "located",
            file=sys.stderr,
        )
    overlap = queries.intersection(source.seen)
    for z in overlap:
        if source.seen[z][1] != (z in locations):
            raise ValueError("Disagreeing exposures")
    with (WORK / f"{source.split}.witnesses").open("w", encoding="ascii") as f:
        for z in sorted(queries):
            print(*z, *locations.get(z, (-1, -1)), file=f)
    print("queries checked_previously observed missing")
    print(len(queries), len(overlap), len(locations), len(queries) - len(locations))
    return queries - locations.keys()


@dataclass
class Totals:
    """Include short hidden answers as misses for six-position proposals."""

    n: int = 0
    proposals: set[Words] = field(default_factory=set)
    long: int = 0
    hits: int = 0
    strings: set[Words] = field(default_factory=set)
    pages: set[int] = field(default_factory=set)

    def add(self, case: Case, z: Words) -> None:
        """Keep all repeated proposals in the first count."""
        self.n += 1
        self.proposals.add(z)
        self.long += 0 not in case.truth
        if z == case.truth:
            self.hits += 1
            self.strings.add(z)
            self.pages.add(case.row)


def report(cases: list[Case], fresh: set[Words]) -> None:
    """Count all new sixes and the subset jointly new for the two writers."""
    table: dict[tuple[str, str], Totals] = defaultdict(Totals)
    for t in cases:
        for key, z, other in (("move", t.move, t.after), ("after", t.after, t.move)):
            if z not in fresh:
                continue
            table[("all", key)].add(t, z)
            if t.clear:
                table[("clear", key)].add(t, z)
            group = "same" if z == other else "different" if other in fresh else "alone"
            table[(group, key)].add(t, z)
    print("group method issued distinct six_left hits strings hit_pages")
    for name, row in sorted(table.items()):
        print(
            *name,
            row.n,
            len(row.proposals),
            row.long,
            row.hits,
            len(row.strings),
            len(row.pages),
        )


def run(split: str) -> None:
    """Check both writing rules only on the common primary switches."""
    source = Materials(split)
    cases, queries = collect(source)
    report(cases, absent(source, queries))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
