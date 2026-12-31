"""Apply corresponding intervals, allowing one to vary in its internal positions."""

from __future__ import annotations

from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.align import intervals, replace
from ai.training.parallel.articles.origins import END, LIMIT, aligned
from ai.training.parallel.compose import columns

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row, Span
    from ai.training.parallel.articles.origins import Prompt


def horizon(tail: Row) -> Row:
    """Count End once, even when the next six positions end before it."""
    return (*tail, END)[:LIMIT]


class Slot(NamedTuple):
    """An occurrence in an ending and its origin within a changed interval."""

    start: int
    width: int
    old: Row
    new: Row
    position: int

    def source(self) -> Row:
        """Take just the repeated part of the old interval."""
        return self.old[self.position : self.position + self.width]

    def left(self) -> Row:
        """Keep each offset from the beginning if the interval is long enough."""
        return self.new[self.position : self.position + self.width]

    def right(self) -> Row:
        """Preserve the distance to the other boundary."""
        stop = len(self.new) - (len(self.old) - self.position - self.width)
        return self.new[max(0, stop - self.width) : max(0, stop)]

    def direct(self) -> Row:
        """Move whole intervals or match positions inside equally long ones."""
        if self.width == len(self.old):
            return self.new
        if len(self.old) == len(self.new):
            return self.left()
        return self.source()

    def whole(self) -> Row:
        """When part of an interval repeats, offer the entire aligned alternative."""
        return self.new

    def candidates(self) -> tuple[Row, ...]:
        """List the possible occupants in a fixed preference order."""
        values = [self.direct(), self.left(), self.right(), self.whole()]
        for n in sorted(range(1, 5), key=lambda n: abs(n - self.width)):
            for i in range(len(self.new) - n + 1):
                y = self.new[i : i + n]
                if all(word.isalpha() for word in y):
                    values.append(y)
        return tuple(
            dict.fromkeys(y for y in values if y and any(w.isalpha() for w in y))
        )


def extents(q: Prompt, pairs: list[Span], start: int) -> Iterator[Slot]:
    """Find contiguous intervals copied into an earlier paragraph's ending."""
    for a, b in pairs:
        if not any(w.isalpha() for w in b):
            continue
        for i, w in enumerate(a):
            if not w.isalpha() or w != q.tail[start]:
                continue
            n = 0
            missing = False
            while (
                i + n < len(a)
                and start + n < len(q.tail)
                and a[i + n] == q.tail[start + n]
            ):
                word = a[i + n]
                n += 1
                if word.isalpha():
                    missing |= word not in q.start
                    if missing:
                        yield Slot(start, n, a, b, i)


def slots(q: Prompt) -> tuple[Slot, ...]:
    """Keep disjoint longest recurrences and mark their corresponding intervals."""
    pairs = list(intervals(q.old, q.start, aligned(q.old, q.start)))
    result = []
    p = 0
    while p < min(LIMIT, len(q.tail)):
        best = max(
            extents(q, pairs, p),
            key=lambda s: (s.width, s.width == len(s.old)),
            default=None,
        )
        if best is not None:
            result.append(best)
            p += best.width
        else:
            p += 1
    return tuple(result)


def parts(
    q: Prompt, changes: tuple[Slot, ...], values: tuple[Row, ...]
) -> Iterator[Row]:
    """Put the proposed occupants in the same order as the original occurrences."""
    i = 0
    for slot, b in zip(changes, values, strict=True):
        yield q.tail[i : slot.start]
        yield b
        i = slot.start + slot.width
    yield q.tail[i:]


def assemble(q: Prompt, changes: tuple[Slot, ...], values: tuple[Row, ...]) -> Row:
    """Supply up to six positions after all changes, allowing unequal lengths."""
    return horizon(tuple(chain.from_iterable(parts(q, changes, values))))


def alone(q: Prompt, changes: tuple[Slot, ...]) -> dict[str, Row]:
    """Compare the transfer against simpler controls on this same source."""
    matched = aligned(q.old, q.start)
    base = set(intervals(q.old, q.start, matched))
    exact = set(base)
    for x, y in base:
        if len(x) == len(y):
            exact.update(columns(x, y))
    proposals = {
        "copy": horizon(q.tail),
        "columns": horizon(replace(q.tail, columns(q.old, q.start))),
        "reuse": horizon(replace(q.tail, base)),
        "split": horizon(replace(q.tail, exact)),
    }
    for name, method in (
        ("direct", Slot.direct),
        ("left", Slot.left),
        ("right", Slot.right),
        ("whole", Slot.whole),
    ):
        values = tuple(method(slot) or slot.source() for slot in changes)
        proposals[name] = assemble(q, changes, values)
    return proposals
