"""After the test, check how far the differences extend across unseen books."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import rows
from ai.training.editions.write.books.run import selected
from ai.training.editions.write.books.split import DATA, SCHEMES
from ai.training.editions.write.run import WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.editions.write.run import Direction

COMPARISONS = (
    ("away2", "size2"),
    ("away2", "raw"),
    *((s + "-other2", s + "-same2") for s in SCHEMES),
)
ARMS = tuple(dict.fromkeys(arm for pair in COMPARISONS for arm in pair))
INDEX = tuple((ARMS.index(a), ARMS.index(b)) for a, b in COMPARISONS)


def success(d: Direction) -> Iterator[tuple[int, list[bool]]]:
    """Match exactly six positions in the same order as the writing requests."""
    base = DATA / f"test.{d.name}"
    with ExitStack() as stack:
        answers = [
            stack.enter_context((base / f"{a}.txt").open(encoding="utf-8"))
            for a in ARMS
        ]
        for (i, _, y, k), replies in zip(
            d.requests("test"), zip(*answers, strict=True), strict=True
        ):
            if len(y) - k < WIDE:
                continue
            words: list[str] = (
                [" ".join(a.split()[:WIDE]) + "\n" for a in replies]
                if k == WIDE
                else list(replies)
            )
            target = " ".join(y[k : k + WIDE]) + "\n"
            yield i, [answer == target for answer in words]


@dataclass
class Breadth:
    """Accumulate overlapping wins before considering their signs."""

    gained: int = 0
    lost: int = 0
    passage: Counter[int] = field(default_factory=Counter)
    direction: Counter[str] = field(default_factory=Counter)

    def change(self, row: int, d: str, delta: int) -> None:
        """Add the difference after taking an identical six-position cut."""
        self.gained += delta > 0
        self.lost += delta < 0
        self.passage[row] += delta
        self.direction[d] += delta

    def write(self, book: str, arms: tuple[str, str], n: int, f: TextIO) -> None:
        """Count signs across passage addresses and within-book directions."""
        print(
            book,
            *arms,
            n,
            self.gained,
            self.lost,
            sum(a > 0 for a in self.passage.values()),
            sum(a < 0 for a in self.passage.values()),
            sum(a > 0 for a in self.direction.values()),
            sum(a < 0 for a in self.direction.values()),
            sep="\t",
            file=f,
        )


def run() -> None:
    """Reconcile the totals with the independent paired counts."""
    names = [r.ref.book for r in rows("test", ("asv",))]
    records: dict[tuple[str, int], Breadth] = defaultdict(Breadth)
    eligible: Counter[str] = Counter()
    for d in selected("test"):
        for i, hits in success(d):
            book = names[i]
            eligible[book] += 1
            for j, (a, b) in enumerate(INDEX):
                if hits[a] != hits[b]:
                    records[(book, j)].change(i, d.name, hits[a] - hits[b])
    counts: Counter[tuple[str, str, str]] = Counter()
    with (DATA / "test.pairs.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            for k in ("gain", "loss"):
                counts[(r["first"], r["second"], k)] += int(r["six_" + k])
    with (DATA / "test.breadth.tsv").open("w", encoding="utf-8") as f:
        print(
            "book",
            "first",
            "second",
            "n",
            "gain",
            "loss",
            "passage_up",
            "passage_down",
            "dir_up",
            "dir_down",
            sep="\t",
            file=f,
        )
        for j, (a, b) in enumerate(COMPARISONS):
            gained = 0
            lost = 0
            for book, n in eligible.items():
                c = records[(book, j)]
                c.write(book, (a, b), n, f)
                gained += c.gained
                lost += c.lost
            if (gained, lost) != (counts[(a, b, "gain")], counts[(a, b, "loss")]):
                raise ValueError("Pairwise totals differ")


if __name__ == "__main__":
    run()
