"""Use a moving Collection once more, now as the origin of its next two columns."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.revisions.movement.data import Words
    from ai.training.revisions.movement.neighbor.width import Cell, Site


class Direction(NamedTuple):
    """Competing placements of a Collection relative to X."""

    forward: int
    reverse: int
    elsewhere: int


class Return:
    """Check where the end of X can land after Y moves past it."""

    def __init__(self, examples: list[Site]) -> None:
        """Only old questions are available, with no knowledge of actual revisions."""
        self.wanted: defaultdict[str, set[Words]] = defaultdict(set)
        self.active: set[tuple[Words, Words]] = set()
        self.right: Counter[tuple[Words, Words]] = Counter()
        self.left: Counter[tuple[Words, Words]] = Counter()
        for s in examples:
            self.wanted[s.x[0]].add(s.x)
            columns = s.tail + s.last
            for i in range(1, len(s.tail) + 1):
                for n in (1, 2):
                    z = columns[i : i + n]
                    if len(z) == n:
                        self.active.add((s.x, z))

    def add(self, row: list[str]) -> None:
        """Count the relation in both directions on all earlier X-bearing leads."""
        for i, w in enumerate(row):
            if w not in self.wanted:
                continue
            for x in self.wanted[w]:
                end = i + len(x)
                if tuple(row[i:end]) != x:
                    continue
                for n in (1, 2):
                    after = tuple(row[end : end + n])
                    before = tuple(row[i - n : i]) if i >= n else ()
                    if len(after) == n and (x, after) in self.active:
                        self.right[(x, after)] += 1
                    if (x, before) in self.active:
                        self.left[(x, before)] += 1

    def ask(self, s: Site, d: int, cell: Cell, *, n: int = 2) -> Direction:
        """Can the proposed trailing Z also follow X? Compare with reversed order."""
        seq = s.tail + s.last
        z = seq[d : d + n]
        if len(z) != n:
            return Direction(0, 0, 0)
        free = cell.pair[(z[0], z[1])] if n == 2 else cell.left[z[0]]
        return Direction(self.right[(s.x, z)], self.left[(s.x, z)], free)

    def widths(self, s: Site, b: int, cell: Cell) -> tuple[int, ...]:
        """Compare the original shifted width with the independent lead proposal."""
        a = s.w
        x, y = self.ask(s, a, cell), self.ask(s, b, cell)
        u, v = self.ask(s, a, cell, n=1), self.ask(s, b, cell, n=1)
        masses = len(s.tail) + len(s.last)
        pair = max(a, b) + 2 <= masses
        single = max(a, b) < masses
        stronger = (
            x.elsewhere > 0
            and y.elsewhere > 0
            and y.forward * x.elsewhere > x.forward * y.elsewhere
        )
        return (
            b if pair and y.forward > x.forward else a,
            b if single and v.forward > u.forward else a,
            b if pair and y.reverse > x.reverse else a,
            b if pair and y.elsewhere > x.elsewhere else a,
            b if pair and y.forward and not x.forward else a,
            b if pair and stronger else a,
        )
