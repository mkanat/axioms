"""Put a paragraph around an answer without consulting annotated locations."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold

if TYPE_CHECKING:
    from ai.training.inquiries.data import Words

RADIUS = 24
START = 1
END = 0
FIRST = 2 * RADIUS + 2
UNKNOWN = -1


def marker(d: int) -> int:
    """Reserve two integer labels per distance for the two directions."""
    if not 0 < abs(d) <= RADIUS:
        raise ValueError(d)
    return 2 * abs(d) + int(d < 0)


def shift(m: int) -> int:
    """Restore the signed displacement represented by a label."""
    if not 2 <= m < FIRST:
        raise ValueError(m)
    return (m // 2) * (-1 if m % 2 else 1)


def first(row: Words, part: Words) -> int:
    """Return the earliest whole-token match, or -1."""
    if part:
        for j, x in enumerate(row):
            if part[0] == x and row[j : j + len(part)] == part:
                return j
    return -1


class Origin(NamedTuple):
    """Position of the answer and the available signed sites in this paragraph."""

    passage: Words
    begin: int
    end: int
    sites: dict[str, tuple[int, ...]]

    @classmethod
    def around(cls, passage: Words, answer: Words) -> Origin:
        """Index every available position outside a whole folded match."""
        p = fold(passage)
        b = first(p, fold(answer))
        if b < 0:
            return cls(passage, -1, -1, {})
        e = b + len(answer)
        sites: dict[str, list[int]] = defaultdict(list)
        for j in range(max(0, b - RADIUS), b):
            sites[p[j]].append(j - b)
        for j in range(e, min(len(p), e + RADIUS)):
            sites[p[j]].append(j - e + 1)
        return cls(passage, b, e, {x: tuple(t) for x, t in sites.items()})

    def at(self, d: int) -> str | None:
        """Read a relative position if available, also allowing controls beyond 24."""
        if self.begin < 0 or not d:
            return None
        j = self.begin + d if d < 0 else self.end + d - 1
        return self.passage[j] if 0 <= j < len(self.passage) else None

    def marks(self, q: Words) -> tuple[int, ...]:
        """Count alignment widths by adding one to the immediately preceding width."""
        last: dict[int, int] = {}
        out = []
        for x in q:
            positions = self.sites.get(x.casefold(), ())
            live = {d: last.get(d - 1, 0) + 1 for d in positions}
            if not live:
                out.append(0)
            else:
                d = min(live, key=lambda j: (-live[j], abs(j), j))
                out.append(marker(d))
            last = live
        return tuple(out)
