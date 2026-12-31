"""Measure the separate contributions of distance and direction in signed cells."""

from __future__ import annotations

from itertools import combinations, permutations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.audit import Answer

NAMES = ("signed", "adjacent", "distance", "direction", "reverse", "either")
type Scores = tuple[int, ...]
type Layout = tuple[tuple[int, int], ...]


def membership(mask: int, d: int) -> Scores:
    """Read the six criteria for one observed set at a proposed signed offset."""
    plus, minus = mask & 31, mask >> 5
    if d < 0:
        plus, minus = minus, plus
    sign = 1 << (abs(d) - 1)
    exact = bool(plus & sign)
    reverse = bool(minus & sign)
    return (
        exact,
        abs(d) == 1 and exact,
        exact or reverse,
        bool(plus),
        reverse,
        bool(mask),
    )


# Internal cells arrive in the order i < j in the original answer. Moving a
# Mass to the other side of its partner changes the sign of the required offset.
PAIRS = tuple(combinations(range(6), 2))


def offsets(order: tuple[int, ...]) -> Layout:
    """Assign each pair its proposed distance and direction in an arrangement."""
    return tuple((i, order.index(b) - order.index(a)) for i, (a, b) in enumerate(PAIRS))


IDENTITY = offsets(tuple(range(6)))
ORDERS = [(p, offsets((0, *p, 5))) for p in permutations((1, 2, 3, 4))]
ACROSS = tuple(enumerate(5 + j - i for i in range(5) for j in range(i + 1)))
READ = {d: [membership(mask, d) for mask in range(1024)] for d in range(-5, 6) if d}


def score(cells: Answer, layout: Layout) -> Scores:
    """Each position pair contributes at most one observation per criterion."""
    signed = adjacent = distance = direction = reverse = either = 0
    for i, d in layout:
        a, b, c, e, f, g = READ[d][cells[i]]
        signed += a
        adjacent += b
        distance += c
        direction += e
        reverse += f
        either += g
    return signed, adjacent, distance, direction, reverse, either


def orders(author: Answer, cells: Answer) -> list[Scores]:
    """Return the author first, and every distinct alternative exactly once."""
    seen: set[tuple[int, ...]] = set()
    choices: list[Scores] = []
    for p, layout in ORDERS:
        value = (author[p[0]], author[p[1]], author[p[2]], author[p[3]])
        if value not in seen:
            seen.add(value)
            choices.append(score(cells, layout))
    return choices


def add(left: Scores, right: Scores) -> Scores:
    """Count all witnessed positions across a pair of openings."""
    return tuple(a + b for a, b in zip(left, right, strict=True))


class Ranking:
    """Give tied arrangements equal shares of the same decision."""

    def __init__(self) -> None:
        """Initialize totals before reading positions."""
        self.count = self.orders = self.other_full = 0
        self.author_full = self.alone = self.excluded = 0
        self.neutral = 0.0
        self.credit = [0.0] * len(NAMES)

    def record(self, choices: list[Scores]) -> None:
        """Rank the author among a fixed set and count every exact survivor."""
        self.count += 1
        self.orders += len(choices)
        self.neutral += 1 / len(choices)
        full = sum(s[0] == 15 for s in choices)
        author = choices[0][0] == 15
        self.author_full += author
        self.other_full += full - author
        self.alone += author and full == 1
        self.excluded += not author and full > 0
        for i, values in enumerate(zip(*choices, strict=True)):
            if i == 5 and min(values) != max(values):
                raise ValueError("Ignoring both direction and distance must tie")
            if values[0] == max(values):
                self.credit[i] += 1 / values.count(values[0])

    def output(self, panel: str) -> None:
        """Report exact counts and average credits."""
        print(
            panel,
            self.count,
            self.orders,
            self.author_full,
            self.other_full,
            self.alone,
            self.excluded,
            *(f"{v / self.count:.8f}" for v in (self.neutral, *self.credit)),
        )


class Choice:
    """Contrast an observed assignment and an alternative under each criterion."""

    def __init__(self) -> None:
        """Keep all ties, including those arising from identical replies."""
        self.count = self.both = self.original = self.other = 0
        self.win = [0] * len(NAMES)
        self.lose = [0] * len(NAMES)

    def record(self, author: Scores, other: Scores, maximum: int) -> None:
        """Count wins and losses, plus decisions requiring every proposed cell."""
        self.count += 1
        self.both += author[0] == other[0] == maximum
        self.original += author[0] == maximum and other[0] != maximum
        self.other += other[0] == maximum and author[0] != maximum
        for i, (a, b) in enumerate(zip(author, other, strict=True)):
            self.win[i] += a > b
            self.lose[i] += a < b

    def output(self, panel: str) -> None:
        """Print wins, ties and losses in author order."""
        print(
            panel,
            self.count,
            self.original,
            self.both,
            self.other,
            *(
                f"{w}/{self.count - w - lost}/{lost}"
                for w, lost in zip(self.win, self.lose, strict=True)
            ),
        )
