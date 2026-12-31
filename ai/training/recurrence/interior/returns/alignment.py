"""Compare the positions on both sides of a proposed interior return."""

from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.interior.returns.witnesses import Choice
    from ai.training.recurrence.ledger import Seq


class Branch(NamedTuple):
    """Signed support in one direction from an internal origin."""

    same: int
    run: int
    old: bool


class Proposal(NamedTuple):
    """The visible and training locations of a recurrent Collection."""

    i: int
    u: int
    j: int
    v: int
    h: int
    left: Branch
    right: Branch
    equal: bool

    def changed(self, p: Choice) -> Seq:
        """Expand the proposed answer and shift later positions when widths differ."""
        source = p.x[self.i : self.i + self.u]
        return p.surface((*p.words[: self.h], *source, *p.words[self.h + self.v :]))

    @property
    def support(self) -> int:
        """Count all positions inside J that agree outside the return itself."""
        return self.left.same + self.right.same

    @property
    def run(self) -> int:
        """Count only uninterrupted agreement at either immediate flank."""
        return self.left.run + self.right.run

    @property
    def old(self) -> int:
        """Count sides at the earlier displacements from B and C."""
        return self.left.old + self.right.old


class Translations:
    """Index equal-spelling positions by displacement from the two origins."""

    def __init__(self, x: Seq, y: Seq) -> None:
        """Keep visible positions in increasing order at each shift."""
        locations: dict[int, list[int]] = defaultdict(list)
        self.index: dict[int, list[int]] = defaultdict(list)
        self.length = len(y) - len(x)
        for j, t in enumerate(y):
            locations[t].append(j)
        for i, t in enumerate(x):
            for j in locations.get(t, ()):
                self.index[j - i].append(i)

    def left(self, i: int, j: int) -> Branch:
        """Translate at the starts of the exchange and read leftward."""
        values: list[int] = self.index.get(j - i, [])
        count = bisect_left(values, i)
        n = 0
        while n < count and values[count - 1 - n] == i - 1 - n:
            n += 1
        return Branch(count, n, i == j)

    def right(self, i: int, j: int) -> Branch:
        """Translate at the ends of the exchange and read rightward."""
        values: list[int] = self.index.get(j - i, [])
        start = bisect_left(values, i)
        n = 0
        while start + n < len(values) and values[start + n] == i + n:
            n += 1
        return Branch(len(values) - start, n, j - i == self.length)


def widths(x: Seq, i: int, letters: bytes) -> Iterator[int]:
    """Require two alphabetic boundaries and an alphabetic word below 100,000."""
    if x[i] <= 0 or not letters[x[i]]:
        return
    rare = False
    for k in range(i, min(i + 5, len(x))):
        if x[k] <= 0:
            break
        rare |= letters[x[k]] == 2
        if rare and letters[x[k]]:
            yield k - i + 1


def returns(p: Choice, letters: bytes) -> Iterator[tuple[int, int, int]]:
    """Locate a recurrence wholly within the symbolic future and its earlier interval."""
    for h, t in enumerate(p.words[:6]):
        if t <= 0 or not letters[t] or t not in p.y:
            continue
        for v in widths(p.words, h, letters):
            for j, y in enumerate(p.y):
                if y == t and p.y[j : j + v] == p.words[h : h + v]:
                    yield h, j, v


def candidates(p: Choice, letters: bytes) -> Iterator[Proposal]:
    """Align two distinct flanks for each allowed pair of widths."""
    items = tuple(returns(p, letters))
    if not items:
        return
    t = Translations(p.x, p.y)
    if not t.index:
        return
    for i in range(len(p.x)):
        sizes = tuple(widths(p.x, i, letters))
        if not sizes:
            continue
        for h, j, v in items:
            left = t.left(i, j)
            for u in sizes:
                right = t.right(i + u, j + v)
                if left.same or right.same:
                    same = p.x[i : i + u] == p.y[j : j + v]
                    yield Proposal(i, u, j, v, h, left, right, same)
