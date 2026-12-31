"""Recursive construction by imposing the paper's full set of signed origins."""

from __future__ import annotations

from collections import Counter, defaultdict
from heapq import nlargest
from typing import TYPE_CHECKING

from .data import END, LIMIT, START

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from .data import Line, Lists, Rows


class Matrix:
    """Map (origin, signed displacement) to the set of occupants."""

    def __init__(self, rows: Rows) -> None:
        """Build once, including both boundaries, without any proposed rows."""
        self.at: dict[tuple[str, int], set[str]] = defaultdict(set)
        self.original = {r for r in rows if len(r) >= 3}
        for row in rows:
            marked = (START, *row, END)
            for i, x in enumerate(marked):
                for j, y in enumerate(marked):
                    if j != i:
                        self.at[(x, j - i)].add(y)

    def accepts(self, row: Line) -> bool:
        """Every pair of positions including Start and End must have a witness."""
        marked = (START, *row, END)
        return len(row) >= 3 and all(
            y in self.at.get((x, j - i), set())
            for i, x in enumerate(marked)
            for j, y in enumerate(marked)
            if j > i
        )

    def changes(self, row: Line) -> Iterator[Line]:
        """Change exactly one word of an admitted row, checking every other origin."""
        marked = (START, *row, END)
        for i in range(1, len(marked) - 1):
            constraints = sorted(
                (self.at[(x, i - j)] for j, x in enumerate(marked) if j != i), key=len
            )
            choices = constraints[0] - {marked[i], START, END}
            for possible in constraints[1:]:
                choices.intersection_update(possible)
                if not choices:
                    break
            for choice in choices:
                yield (*row[: i - 1], choice, *row[i:])

    def layers(self, depth: int) -> Iterator[Counter[Line]]:
        """Breadth first, counting distinct parents at shortest distance."""
        seen = self.original.copy()
        current: Iterable[Line] = self.original
        for _ in range(depth):
            layer = Counter(
                new
                for parent in current
                for new in self.changes(parent)
                if new not in seen
            )
            yield layer
            seen.update(layer)
            current = layer

    def ranked(self, depth: int = 3, limit: int = LIMIT) -> Lists:
        """Separate successive layers to expose any cost of reuse."""
        return {
            f"step{i}": nlargest(
                limit, ((n, " ".join(row)) for row, n in layer.items())
            )
            for i, layer in enumerate(self.layers(depth), 1)
        }
