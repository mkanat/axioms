"""Count exact author matches and both directions of change on identical questions."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.expand.inputs import BASE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand.cards import Answer
    from ai.training.descriptions.expand.inputs import Words


class Article(NamedTuple):
    """Use provenance only in the evaluation pass."""

    number: int
    name: Words
    d: Words
    body: Words
    ordinal: int


def articles(part: str, cut: int, *, pilot: bool = False) -> Iterator[Article]:
    """Visit precisely the rows for which requests could be issued."""
    with (
        (BASE / f"{part}.clean.txt").open(encoding="utf-8") as brief,
        (BASE / f"{part}.first.txt").open(encoding="utf-8") as plain,
        (BASE.parent / "links" / f"{part}.pages").open(encoding="utf-8") as labels,
    ):
        for i, (a, b, c) in enumerate(zip(brief, plain, labels, strict=True)):
            if pilot and i >= 500:
                break
            d, p = tuple(a.casefold().split()), tuple(b.casefold().split())
            if not d or not p or len(p) < cut:
                continue
            fields = c.split("\t")
            name = tuple(tokenize(fields[6]).casefold().split())
            yield Article(i, name, d, p, int(fields[4]))


class Grade(NamedTuple):
    """Record prefix correctness at each width, precision of stopping and contact."""

    first: bool
    two: bool
    three: bool
    six: bool
    through: bool
    segment: bool
    complete: bool
    left: bool


def check(a: Answer, target: Words, slot: tuple[int, int] | None = None) -> Grade:
    """Count an explicit End at +1 only where the author stopped there too.

    A segment is a complete generated statement ending on an author's token
    boundary. A complete answer also requires the author to stop at that point.
    """
    out = a.tokens
    ended = a.status == "end"
    first = out[0] == target[0] if out and target else ended and not out and not target
    complete = ended and out == target
    two = len(target) >= 2 and out[:2] == target[:2]
    three = len(target) >= 3 and out[:3] == target[:3]
    six = len(target) >= 6 and out[:6] == target[:6]
    through = six or (len(target) < 6 and complete)
    segment = ended and bool(out) and target[: len(out)] == out
    left = False
    if slot:
        k, stop = slot
        if k <= 0 or stop <= 0:
            raise ValueError("Missing connector")
        left = target[k - 1] == out[stop - 1]
    return Grade(first, two, three, six, through, segment, complete, left)


class Graded(NamedTuple):
    """Retain both proposed and reference information for a single question."""

    answer: Answer
    result: Grade
    length: int
    placed: bool


def grade(a: Answer, target: Words, slot: int = 0, description: int = 0) -> Graded:
    """Check each answer once, including the position to the left of D if given."""
    g = check(a, target, (slot, len(a.tokens) - description - 1) if slot else None)
    return Graded(a, g, len(target), bool(slot))


@dataclass(slots=True)
class Totals:
    """Report one row per paired experiment and controls."""

    n: int = 0
    n2: int = 0
    n3: int = 0
    n6: int = 0
    answered: int = 0
    ended: int = 0
    differs: int = 0
    next: int = 0
    up1: int = 0
    down1: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    up6: int = 0
    down6: int = 0
    through: int = 0
    up: int = 0
    down: int = 0
    segment: int = 0
    gain_seg: int = 0
    loss_seg: int = 0
    complete: int = 0
    gain_end: int = 0
    loss_end: int = 0
    placed: int = 0
    left: int = 0
    left_up: int = 0
    left_down: int = 0

    def add(self, left: Graded, right: Graded) -> None:
        """Use the same denominator in each direction."""
        a, g, n, placed = left
        b, before, n2, placed2 = right
        if n != n2 or placed != placed2 or a.page != b.page or a.cut != b.cut:
            raise ValueError("Comparisons refer to different questions")
        changed = a != b
        self.n += 1
        self.n2 += n >= 2
        self.n3 += n >= 3
        self.n6 += n >= 6
        self.answered += a.status != "pass"
        self.ended += a.status == "end"
        self.differs += changed
        self.next += g.first
        self.up1 += g.first and not before.first
        self.down1 += before.first and not g.first
        self.two += g.two
        self.three += g.three
        self.six += g.six
        self.up6 += g.six and not before.six
        self.down6 += before.six and not g.six
        self.through += g.through
        self.up += g.through and not before.through
        self.down += before.through and not g.through
        self.segment += g.segment
        self.gain_seg += g.segment and not before.segment
        self.loss_seg += before.segment and not g.segment
        self.complete += g.complete
        self.gain_end += g.complete and not before.complete
        self.loss_end += before.complete and not g.complete
        self.placed += placed
        self.left += g.left
        self.left_up += g.left and not before.left
        self.left_down += before.left and not g.left


class Panels:
    """Complete and partial cases stay distinguishable in each report."""

    def __init__(self) -> None:
        """Separate the chosen and comparison answers by name."""
        self.cells: dict[tuple[str, str, str], Totals] = defaultdict(Totals)

    def compare(
        self, group: str, name: str, basis: str, slate: dict[str, Graded]
    ) -> None:
        """Ask two paired questions about the same withheld text."""
        self.cells[(group, name, basis)].add(slate[name], slate[basis])

    def save(self, path: Path) -> None:
        """Keep the raw opportunities and paired counts alongside every total."""
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            names = [x.name for x in fields(Totals)]
            writer.writerow(("group", "method", "versus", *names))
            for key, v in sorted(self.cells.items()):
                writer.writerow((*key, *(getattr(v, k) for k in names)))
