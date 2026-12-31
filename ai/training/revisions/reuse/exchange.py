"""Identify changing Collections between unchanged pairs of Masses."""

from __future__ import annotations

from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

type Words = tuple[str, ...]
type Pair = tuple[str, str]

START = "\0"
END = "\1"
WIDTH = 5
DEPTH = 6


class Passage(NamedTuple):
    """Two visible paragraphs in one earlier position on a page."""

    old: Words
    new: Words


class Change(NamedTuple):
    """X at i in the earlier version gives way to Y at j in the later one."""

    i: int
    j: int
    x: Words
    y: Words


def tokens(text: str) -> Words:
    """Retain case and the exact supplied tokens, reserving row boundaries."""
    row = tuple(text.split())
    if START in row or END in row:
        raise ValueError("Row contains a boundary token")
    return row


def _anchors(row: Words) -> dict[Pair, int]:
    """Map adjacent pairs to start offsets, or to -1 when repeated."""
    out: dict[Pair, int] = {}
    for i, pair in enumerate(pairwise(row)):
        out[pair] = -1 if pair in out else i
    return out


def changes(p: Passage) -> Iterator[Change]:
    """Observe bounded intervals between unique, consecutive pairs in both versions."""
    if p.old == p.new:
        return
    old = (START, START, *p.old, END, END)
    new = (START, START, *p.new, END, END)
    first = _anchors(old)
    second = _anchors(new)
    # Python dict preserves first-appearance order. Only unique pairs survive.
    aligned = [
        (i, j)
        for pair, i in first.items()
        if i >= 0 and (j := second.get(pair, -1)) >= 0
    ]
    order = {j: t for t, j in enumerate(sorted(j for _, j in aligned))}
    for (a, b), (k, r) in pairwise(aligned):
        i, j = a, b
        if k < i + 3 or r < j + 3 or order[r] != order[j] + 1:
            continue
        # The matching pairs may extend into identical material with
        # repeated anchors. Remove it symmetrically on the two sides.
        x = p.old[i : k - 2]
        y = p.new[j : r - 2]
        while x and y and x[0] == y[0]:
            i += 1
            j += 1
            x = x[1:]
            y = y[1:]
        while x and y and x[-1] == y[-1]:
            x = x[:-1]
            y = y[:-1]
        if not (1 <= len(x) <= WIDTH and 1 <= len(y) <= WIDTH):
            continue
        # Require at least two actual Masses among the four anchor
        # positions. Start and End can license one side by themselves.
        left = sum(t != START for t in old[i : i + 2])
        right = sum(t != END for t in old[i + len(x) + 2 : i + len(x) + 4])
        if left + right >= 2:
            yield Change(i, j, x, y)


def places(row: Words, x: Words) -> Iterator[int]:
    """Locate exact contiguous occurrences, including overlaps."""
    m = len(x)
    for i, w in enumerate(row):
        if w == x[0] and row[i : i + m] == x:
            yield i


class Columns(NamedTuple):
    """Six signed positions from either edge, nearest first on each side."""

    left: Words
    right: Words

    def same(self, other: Columns) -> Columns:
        """Keep the Mass in a column only if both versions agree there."""
        return Columns(
            *(
                tuple(a if a == b else "" for a, b in zip(u, v, strict=False))
                for u, v in zip(self, other, strict=True)
            )
        )


def columns(row: Words, i: int, width: int) -> Columns:
    """Include each boundary at its own signed displacement."""
    stop = i + width
    left = tuple(reversed(row[max(0, i - DEPTH) : i]))
    right = row[stop : stop + DEPTH]
    if len(left) < DEPTH:
        left += (START,)
    if len(right) < DEPTH:
        right += (END,)
    return Columns(left, right)


class Shared(NamedTuple):
    """Number of matched columns, with several ways of losing direction."""

    same: int
    left: int
    near: int
    touch: int
    flipped: int
    shifted: int
    anywhere: int
    unsigned: int

    @property
    def sides(self) -> bool:
        """Evidence reaches the current place from both directions."""
        return 0 < self.left < self.same


def _agree(a: Words, b: Words) -> int:
    return sum(s == t for s, t in zip(a, b, strict=False))


def shared(given: Columns, use: Columns) -> Shared:
    """Compare two uses by fixed offsets or by the same Masses in other positions."""
    a, b = given
    c, d = use
    same = _agree(a, c)
    touch = int(a[0] == c[0]) + int(b[0] == d[0])
    unsigned = 0
    for i in range(max(len(a), len(b))):
        ar = a[i] if i < len(a) else None
        br = b[i] if i < len(b) else None
        cr = c[i] if i < len(c) else ""
        dr = d[i] if i < len(d) else ""
        unsigned += max(int(ar == cr) + int(br == dr), int(ar == dr) + int(br == cr))
    return Shared(
        same + _agree(b, d),
        same,
        _agree(a[:2], c[:2]) + _agree(b[:2], d[:2]),
        touch,
        _agree(a, d) + _agree(b, c),
        _agree(a, c[1:] + c[:1]) + _agree(b, d[1:] + d[:1]),
        (Counter(a + b) & Counter(c + d)).total(),
        unsigned,
    )
