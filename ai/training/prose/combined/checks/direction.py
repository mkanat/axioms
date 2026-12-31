"""Separate immediate Y X Y repetitions from evidence of a reversed ordered pair."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import product
from mmap import ACCESS_READ, mmap
from struct import pack
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import numbers, rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.combined.checks.report import Row, Seq

type Condition = tuple[str, int, bool, bool, bool]
type Key = tuple[str, str, str]


def contains(data: bytes | mmap, pair: bytes, start: int, end: int) -> bool:
    """Find an aligned occurrence strictly before the exclusive word boundary."""
    lo, hi = start * 4, end * 4
    while lo < hi:
        i = data.find(pair, lo, hi)
        if i < 0:
            return False
        if not i % 4:
            return True
        lo = i + 1
    return False


@dataclass(slots=True, frozen=True)
class Proposal:
    """Retain spelling identity and observable left-side controls."""

    source: str
    page: int
    x: int
    y: int
    letter_x: bool
    letter_y: bool
    known_x: bool
    known_y: bool
    seen_before: bool
    seen_earlier: bool
    in_training: bool
    previous: tuple[int, int]
    actual: int

    @property
    def hit(self) -> bool:
        """An immediate author End means the real proposal failed."""
        return self.y == self.actual

    @property
    def where(self) -> str:
        """Separate the visible edge even when another source also contains Y X."""
        if self.previous[0] == self.y:
            return "ending"
        if self.seen_before or self.seen_earlier:
            return "article"
        return "training" if self.in_training else "absent"

    @property
    def condition(self) -> Condition:
        """The exact features that must agree in a matched pair."""
        return self.source, self.y, self.letter_x, self.known_x, bool(self.previous[0])

    def groups(self) -> Iterator[str]:
        """Report spelling classes before looking at either outcome."""
        yield "all"
        yield self.source
        yield ("both_other", "y_other", "x_other", "letters")[
            self.letter_x + 2 * self.letter_y
        ]
        yield ("both_unknown", "unknown_y", "unknown_x", "both_known")[
            self.known_x + 2 * self.known_y
        ]

    def evidence(self) -> Iterator[str]:
        """List overlapping sources of support alongside the exclusive grouping."""
        yield "all"
        yield self.where
        if self.where != "absent":
            yield "reversed"
        if self.seen_before:
            yield "other_in_paragraph"
        if self.seen_earlier:
            yield "earlier_paragraph"
        if self.in_training:
            yield "in_training"


class Opening:
    """Consult only published replies and actual visible article positions."""

    def __init__(self, t: Trial) -> None:
        """Locate the local spelling vocabulary and paragraph boundaries."""
        self.starts = numbers(t.inputs / "starts")
        self.pages = numbers(t.inputs / "pages")
        self.replies = numbers(t.work / "replay.next")
        self.keys = self.replies[::7]
        self.limit = (t.home / "links" / "index" / "counts").stat().st_size // 4 - 1
        self.letters = (t.inputs / "letters").read_bytes()
        with (t.inputs / "text").open("rb") as f:
            self.raw = mmap(f.fileno(), 0, access=ACCESS_READ)
        self.text = memoryview(self.raw).cast("I")

    def check(self, r: Row) -> Proposal:
        """Validate the reversal measurement with an independent direct comparison."""
        n, row, page = (int(r[k]) for k in ("cut", "row", "page"))
        pos = n + row + 2
        start = self.starts[row]
        site = bisect_left(self.keys, n)
        if (
            site >= len(self.keys)
            or self.keys[site] != n
            or self.pages[row] != page
            or int(r["absent_pairs"]) != 1
        ):
            raise ValueError("Absent proposal")
        x, y = self.text[pos], self.replies[7 * site + 1]
        begin = self.starts[bisect_left(self.pages, page)]
        backwards = pack("<II", y, x)
        pair = Proposal(
            r["source"],
            page,
            x,
            y,
            bool(self.letters[x]),
            bool(self.letters[y]),
            x < self.limit,
            y < self.limit,
            contains(self.raw, backwards, start, pos),
            contains(self.raw, backwards, begin, start),
            bool(int(r["reverse_t"])),
            (self.text[pos - 1], self.text[pos - 2] if pos >= start + 2 else 0),
            self.text[pos + 1],
        )
        if (
            pair.hit != bool(int(r["exact"]))
            or bool(pair.actual) != bool(int(r["eligible"]))
            or (pair.where in {"ending", "article"}) != bool(int(r["reverse_local"]))
            or (pair.letter_x and pair.letter_y) != bool(int(r["letters"]))
            or (not pair.known_x or not pair.known_y) != bool(int(r["unknown"]))
        ):
            raise ValueError((r, pair))
        return pair


@dataclass(slots=True)
class Score:
    """Compare on the same questions with and without left-hand alternatives."""

    n: int = 0
    active: int = 0
    correct: int = 0
    trial: int = 0
    other: int = 0
    changed: int = 0
    gains: int = 0
    losses: int = 0

    def add(self, p: Proposal, offset: int) -> None:
        """Use zero as an unavailable earlier position."""
        self.n += 1
        self.correct += p.hit
        if other := p.previous[offset]:
            self.active += 1
            prior = other == p.actual
            self.trial += p.hit
            self.other += prior
            self.changed += p.y != other
            self.gains += p.hit and not prior
            self.losses += prior and not p.hit

    def totals(self) -> Seq:
        """Report separate exposure to this comparison."""
        return (
            self.n,
            self.correct,
            self.active,
            self.trial,
            self.other,
            self.changed,
            self.gains,
            self.losses,
        )


@dataclass(slots=True)
class Paired:
    """Compare first occurrences of two distinct pairs in different articles."""

    n: int = 0
    control: int = 0
    trial: int = 0
    up: int = 0
    down: int = 0
    articles: set[int] = field(default_factory=set)
    others: set[int] = field(default_factory=set)

    def add(self, p: Proposal, q: Proposal) -> None:
        """Count the cases and the number with only one correct answer."""
        self.n += 1
        self.control += q.hit
        self.trial += p.hit
        self.up += p.hit and not q.hit
        self.down += q.hit and not p.hit
        self.articles.add(p.page)
        self.others.add(q.page)

    def totals(self) -> Seq:
        """Keep the two sides' article support separate."""
        return (
            self.n,
            self.control,
            self.trial,
            self.up,
            self.down,
            len(self.articles),
            len(self.others),
        )


def pairs(items: list[Proposal], where: str) -> Iterator[tuple[Proposal, Proposal]]:
    """Take no more than one control per first encounter and comparison."""
    opponents: defaultdict[Condition, list[Proposal]] = defaultdict(list)
    for item in items:
        if item.where == "absent":
            opponents[item.condition].append(item)
    for p in items:
        if p.where == where:
            candidates = opponents[p.condition]
            for i, q in enumerate(candidates):
                if p.page != q.page:
                    yield p, candidates.pop(i)
                    break


def compare(t: Trial, items: list[Proposal]) -> None:
    """Run the matched comparisons both ways in the already deduplicated list."""
    stats: defaultdict[Key, Paired] = defaultdict(Paired)
    for order in ("forward", "reverse"):
        for kind in ("ending", "article", "training"):
            for p, q in pairs(items if order == "forward" else items[::-1], kind):
                for label in p.groups():
                    stats[(order, kind, label)].add(p, q)
    with (t.work / "direction_pairs.tsv").open("w", encoding="ascii") as f:
        print(
            "order\tevidence\tgroup\tn\tcontrol\tobserved\tup\tdown\tpages\tcontrol_pages",
            file=f,
        )
        for key, item in sorted(stats.items()):
            print(*key, *item.totals(), sep="\t", file=f)


def run(t: Trial) -> None:
    """Report full counts, the first occurrence per spelling and matched alternatives."""
    data = Opening(t)
    first: dict[tuple[int, int], Proposal] = {}
    scores: defaultdict[tuple[str, str, str, int], Score] = defaultdict(Score)
    for item in rows(t.work / "issued.tsv"):
        if item["trial"] != "next":
            continue
        p = data.check(item)
        key = p.x, p.y
        for scope in ("all", "first") if key not in first else ("all",):
            for kind in p.evidence():
                for label, offset in product(p.groups(), (0, 1)):
                    scores[(scope, kind, label, offset + 1)].add(p, offset)
        first.setdefault(key, p)
    with (t.work / "direction.tsv").open("w", encoding="ascii") as f:
        print(
            "set\tevidence\tgroup\tback\tn\tcorrect\tactive\ttrial\techo\tchanged\tgains\tlosses",
            file=f,
        )
        for key, v in sorted(scores.items()):
            print(*key, *v.totals(), sep="\t", file=f)
    compare(t, list(first.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    a = parser.parse_args()
    run(Trial(a.split, a.pilot))
