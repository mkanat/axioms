"""Locate visible questions and look for occurrences in the supplied paragraphs."""

from __future__ import annotations

from array import array
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.metrics import LIMIT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path
    from typing import BinaryIO

    from ai.training.prose.live.names import Words


LAST = LIMIT - 6
ANSWER = Struct("<10I")


class Pair(NamedTuple):
    """Second start, distance and observed continuation of an eligible repeat."""

    start: int
    d: int
    available: int
    matched: int
    head: bool
    proposed: Words


def pairs(row: Words) -> Iterator[Pair]:
    """Enumerate all forecasts after three or five, in second-start then d order.

    At d=1 or 2 the first six is still being written at the three-position
    question. Retain only five-position opportunities there. The proposed span
    always comes entirely from what is visible, even on a miss.
    """
    starts: dict[Words, list[int]] = {}
    for j in range(len(row) - 2):
        key = row[j : j + 3]
        earlier = starts.get(key)
        if earlier is None:
            starts[key] = [j]
            continue
        for i in reversed(earlier):
            d = j - i
            if d > LAST:
                break
            available = min(6, len(row) - j)
            matched = 3
            while matched < available and row[i + matched] == row[j + matched]:
                matched += 1
            if d < 3 and matched < 5:
                continue
            head = i == 0 or row[i - 1] != row[j - 1]
            yield Pair(j, d, available, matched, head, row[i:j] + row[i : i + 6])
        earlier.append(j)


def possible(length: int) -> int:
    """Count ordered pairs with both full sixes, allowing overlap."""
    starts = max(0, length - 5)
    last = min(starts, LAST)
    return last * starts - last * (last + 1) // 2


class Flags(NamedTuple):
    """Six questions applied separately to training and supplied article text."""

    seen: bool
    any: bool
    exact: bool
    near: bool
    halves: bool
    literal: bool

    def either(self, other: Flags) -> Flags:
        """Keep each source's pair of triple witnesses together."""
        return Flags(*(x or y for x, y in zip(self, other, strict=True)))


class Evidence(NamedTuple):
    """The scanner's training addresses and sets of distances, with bit zero clear."""

    count: int
    first: int
    distances: int
    left: int
    right: int
    exact: int
    intact: int
    three: int
    five: int
    varied: int

    def flags(self, d: int) -> Flags:
        """Exclude 31 from 'any'. It is a neighbor only when d is 30."""
        bit = 1 << d
        exact = bool(self.distances & bit)
        if (
            exact != bool(self.exact)
            or bool(self.count) != bool(self.first)
            or self.distances & (~self.left | ~self.right | 1)
            or (self.distances and self.count < 2)
        ):
            raise ValueError("Inconsistent training observations")
        if (self.intact and not exact) or (d <= 6 and exact != bool(self.intact)):
            raise ValueError("Inconsistent intact span")
        if not self.varied <= exact <= self.five <= self.three <= bool(self.first):
            raise ValueError("Inconsistent partial repetition")
        if d <= 6 and self.varied:
            raise ValueError("No space for variation")
        return Flags(
            bool(self.count),
            bool(self.distances & ((1 << (LAST + 1)) - 1)),
            exact,
            bool(self.distances & ((bit >> 1) | (bit << 1))),
            bool(self.left & self.right & bit),
            bool(self.intact),
        )


def positions(row: Words, g: Words) -> Iterator[int]:
    """Find each occurrence, including overlaps, by direct comparison."""
    i = 0
    while i + len(g) <= len(row):
        try:
            i = row.index(g[0], i)
        except ValueError:
            break
        if row[i : i + len(g)] == g:
            yield i
        i += 1


def supplied(rows: Iterable[Words], proposed: Words) -> Flags:
    """Use each earlier paragraph separately and only the visible current prefix."""
    d = len(proposed) - 6
    g = proposed[:6]
    seen = any_d = exact = near = left = right = literal = False
    for row in rows:
        for i in positions(row, g):
            seen = True
            literal |= row[i : i + len(proposed)] == proposed
            for j in positions(row[i + 1 : i + LAST + 7], g):
                delta = j + 1
                any_d |= delta <= LAST
                exact |= delta == d
                near |= abs(delta - d) == 1
        if not left:
            left = any(row[i + d : i + d + 3] == g[:3] for i in positions(row, g[:3]))
        if not right:
            right = any(row[i + d : i + d + 3] == g[3:] for i in positions(row, g[3:]))
    return Flags(seen, any_d, exact, near, left and right, literal)


def ask(out: BinaryIO, proposed: Words) -> None:
    """Pass the scanner the proposed interval without the observed outcome."""
    out.write(array("I", (len(proposed), *proposed)).tobytes())


def answers(folder: Path) -> Iterator[Evidence]:
    """Read the fixed-size replies in question order."""
    with (folder / "answers").open("rb") as stream:
        for block in iter(lambda: stream.read(8192 * ANSWER.size), b""):
            for fields in ANSWER.iter_unpack(block):
                yield Evidence(*fields)
