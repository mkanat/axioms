"""Separate the effects of reversing earlier positions on eligibility and spelling."""

from __future__ import annotations

import argparse
import csv
import mmap
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from struct import Struct
from typing import NamedTuple

from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.check.replay import Record

ROW = Struct("<II96xIHHBBHIHHBBH")
TRIGGERS = ("neither", "ordinary", "mirror", "both")


def triggered(rank: int, w: int) -> bool:
    """Interpret the ledger rank as matches beyond X and ending agreement."""
    extra, ending = divmod(rank, 8)
    return extra > w and ending >= 1


class Trial(NamedTuple):
    """Earlier position, two ballots and eligibility on each side."""

    number: int
    distance: int
    raw: Record
    mirror: Record
    left: bool
    right: bool

    @property
    def label(self) -> str:
        """Partition the union by the two placement criteria."""
        return TRIGGERS[int(self.left) + 2 * int(self.right)]

    def levels(self, prefix: tuple[int, ...]) -> list[str]:
        """Within shared eligibility, control evidence strength at the decision point."""
        if not self.left or not self.right:
            return []
        free = tuple(
            x for j, x in enumerate(reversed(prefix), 1) if j not in {1, self.distance}
        )
        if free == free[::-1]:
            if self.raw != self.mirror:
                raise ValueError("Identical reflected words changed the choice")
            return ["both_identical"]
        levels = ["both_moved"]
        if self.raw.rank == self.mirror.rank:
            levels.append("both_rank")
            if self.raw[1:] == self.mirror[1:]:
                levels.append("both_evidence")
        return levels


def alternatives(source: Corpus) -> list[Trial]:
    """Take every opening with at least one passing decision."""
    out = []
    data = words(source.ledger / f"{source.split}.rows")
    for row in ROW.iter_unpack(data):
        width = source.one[8 * int(row[0])]
        left, right = triggered(row[5], width), triggered(row[11], width)
        if left or right:
            out.append(
                Trial(row[0], row[1], Record(*row[2:8]), Record(*row[8:]), left, right)
            )
    return out


def spellings(source: Corpus, cases: list[Trial]) -> dict[int, int]:
    """Read only the training positions supplying one of the two choices."""
    positions = {
        record.address
        for case in cases
        for record in (case.raw, case.mirror)
        if record.address
    }
    with (
        (source.root / "links" / "index" / "text").open("rb") as file,
        mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as raw,
    ):
        raw.madvise(mmap.MADV_RANDOM)
        with memoryview(raw).cast("I") as values:
            return {pos: values[pos] for pos in sorted(positions)}


@dataclass
class Comparison:
    """Count both sides at the same openings."""

    ordinary: int = 0
    reflected: int = 0
    different: int = 0
    win: int = 0
    loss: int = 0
    margins: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, actual: int, left: int, right: int) -> None:
        """Count a win when only ordinary order exactly matches the author."""
        self.ordinary += left == actual
        self.reflected += right == actual
        if left != right:
            self.different += 1
            self.win += left == actual
            self.loss += right == actual
            self.margins[page] += (left == actual) - (right == actual)

    def values(self) -> tuple[int, ...]:
        """Return exact counts and article signs."""
        return (
            self.ordinary,
            self.reflected,
            self.different,
            self.win,
            self.loss,
            sum(d > 0 for d in self.margins.values()),
            sum(d < 0 for d in self.margins.values()),
        )


class Answers(NamedTuple):
    """Actual next Mass, literal choice and directions before and after applying each gate."""

    actual: int
    original: int
    raw: int
    mirror: int
    primary: int
    reflect: int


@dataclass
class Pair:
    """Compare allowing both proposals with retaining only the passing ones."""

    n: int = 0
    literal: int = 0
    pages: set[int] = field(default_factory=set)
    raw: Comparison = field(default_factory=Comparison)
    gated: Comparison = field(default_factory=Comparison)

    def add(self, page: int, a: Answers) -> None:
        """Use the same first-position reference on each side."""
        self.pages.add(page)
        self.n += 1
        self.literal += a.original == a.actual
        self.raw.add(page, a.actual, a.raw, a.mirror)
        self.gated.add(page, a.actual, a.primary, a.reflect)


def compare(source: Corpus) -> dict[str, Pair]:
    """Preserve the first qualifying comparison per page in two ways."""
    cases = alternatives(source)
    inventory = spellings(source, cases)
    previous = words(source.work / "original")
    pages = words(source.prose / source.split / "pages")
    results: dict[str, Pair] = defaultdict(Pair)
    for c in cases:
        n = c.number
        prefix, target = source.opening(n)
        page = pages[bisect_right(source.first, n) - 1]
        old = previous[n]
        a = inventory.get(c.raw.address, old)
        b = inventory.get(c.mirror.address, old)
        answer = Answers(target, old, a, b, a if c.left else old, b if c.right else old)
        if page not in results["union"].pages:
            results["disjoint_" + c.label].add(page, answer)
        labels = ["union", c.label, *c.levels(prefix)]
        if c.left:
            labels.append("ordinary_passes")
        if c.right:
            labels.append("mirror_passes")
        for label in labels:
            if page not in results[label].pages:
                results["first_" + label].add(page, answer)
            results[label].add(page, answer)
    return results


def report(source: Corpus) -> None:
    """Check the existing comparison and add joint-eligibility counts."""
    rows = compare(source)
    main = rows["ordinary_passes"]
    with (source.stats / "report").open(encoding="utf-8") as f:
        reference = next(
            r
            for r in csv.DictReader(f, delimiter="\t")
            if r["group"] == "against_filed" and r["method"] == "reversed"
        )
    if main.raw.values() != tuple(
        int(reference[k])
        for k in (
            "after",
            "before",
            "changed",
            "gain",
            "loss",
            "pages_up",
            "pages_down",
        )
    ):
        raise ValueError("Raw comparison differs on ordinary eligible cuts")
    print("group mode n pages literal ordinary reflected different win loss up down")
    for name, p in rows.items():
        for mode, outcome in (("raw", p.raw), ("gated", p.gated)):
            print(name, mode, p.n, len(p.pages), p.literal, *outcome.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    report(Corpus(parser.parse_args().dataset))
