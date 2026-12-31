"""Explore the effect of letting a unique guess serve as a later observation."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.passages.run import (
    Index,
    Match,
    agree,
    frame,
    positions,
    rows,
    training,
)

if TYPE_CHECKING:
    from ai.training.passages.run import Choices, Frame


def merge(x: Match, y: Match) -> Match:
    """Reconstruct a joint search from its two partitions."""
    if x.strength == y.strength:
        return Match(x.strength, x.counts + y.counts)
    return x if x.strength > y.strength else y


@dataclass
class Pending:
    """A row awaiting insertion, with a guess and no reference answer."""

    row: list[str]
    pos: int
    number: int
    guess: str


@dataclass
class Loop:
    """Hold back the most recent prediction until its next effect can be measured."""

    visible: Index = field(default_factory=Index)
    filled: Index = field(default_factory=Index)
    last: Pending | None = None

    def predict(
        self, train: Index, query: Frame, start: int
    ) -> tuple[Choices, Choices, Choices | None]:
        """Compare no feedback, all guesses, and all except the last guess."""
        static, _ = train.align(query)
        without = None
        base = agree(static, *self.visible.align(query, start), self.visible.frequency)
        if self.last:
            pending, self.last = self.last, None
            extra = Index()
            extra.add(pending.row, pending.number)
            doc, passage = self.filled.align(query, start)
            row, recent = extra.align(query, start)
            freq = Counter(
                {
                    w: self.filled.frequency[w] + extra.frequency[w]
                    for w in static.counts
                }
            )
            without = agree(static, merge(doc, row), merge(passage, recent), freq)
            pending.row[pending.pos] = pending.guess
            self.filled.add(pending.row, pending.number)
        live = agree(static, *self.filled.align(query, start), self.filled.frequency)
        return base, live, without

    def advance(
        self, row: list[str], number: int, pos: int | None, picks: Choices
    ) -> None:
        """Add all visible words. Only singleton decisions may fill holes."""
        self.visible.add(row, number)
        if pos is not None and len(picks) == 1:
            self.last = Pending(row.copy(), pos, number, next(iter(picks)))
        else:
            self.filled.add(row, number)


@dataclass
class Comparison:
    """Count changes and exact top-one credit before and after an intervention."""

    n: int = 0
    changed: int = 0
    gains: int = 0
    losses: int = 0
    before: Fraction = Fraction()
    after: Fraction = Fraction()

    def score(self, answer: str, off: Choices, on: Choices) -> None:
        """Measure effects after prediction."""
        x = Fraction(1, len(off)) if answer in off else Fraction()
        y = Fraction(1, len(on)) if answer in on else Fraction()
        self.n += 1
        self.changed += off != on
        self.gains += y > x
        self.losses += y < x
        self.before += x
        self.after += y

    def show(self, label: str) -> None:
        """Print effects including neutral changes."""
        print(
            label,
            self.n,
            self.changed,
            self.gains,
            self.losses,
            round(float(self.before), 2),
            round(float(self.after), 2),
        )


def run(root: Path, part: str, *, changes: bool = False) -> None:
    """Run the same masked cases as the frozen agreement rule."""
    train = training(root)
    holes = positions(root / f"{part}.tsv")
    previous, loop = "", Loop()
    comparisons = {
        key: Comparison() for key in ("all", "previous-correct", "previous-wrong")
    }
    proposals: Counter[str] = Counter()
    prior_hit = False
    for number, (doc, row) in enumerate(rows(root, part)):
        if doc != previous:
            previous, loop = doc, Loop()
        pos = holes.get(number)
        if pos is None:
            loop.advance(row, number, None, set())
            continue
        answer, row[pos] = row[pos], ""
        prior = loop.last
        base, live, without = loop.predict(
            train, frame(row, pos), number - (2 if root.name == "wiki" else 16)
        )
        comparisons["all"].score(answer, base, live)
        if without is not None and prior is not None:
            if changes and without != live:
                print(
                    doc,
                    prior.number,
                    prior.guess,
                    "at",
                    number,
                    frame(row, pos),
                    sorted(without),
                    "->",
                    sorted(live),
                    "original",
                    answer,
                )
            comparisons["previous-correct" if prior_hit else "previous-wrong"].score(
                answer, without, live
            )
        prior_hit = live == {answer}
        proposals["writes"] += len(live) == 1
        proposals["hits"] += prior_hit
        loop.advance(row, number, pos, live)
    print(
        root.name,
        part,
        "unique writes",
        proposals["writes"],
        "correct",
        proposals["hits"],
    )
    print("comparison n changed gains losses credit-before credit-after")
    for label, comparison in comparisons.items():
        comparison.show(label)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["brown", "books", "wiki"])
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument(
        "--changes",
        action="store_true",
        help="Show the previous guess and how it changes the next decision.",
    )
    args = parser.parse_args()
    run(Path("tmp/symbols") / args.corpus, args.split, changes=args.changes)
