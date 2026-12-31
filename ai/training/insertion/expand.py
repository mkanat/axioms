"""Widen an observed interval without replacing any of its surrounding Masses."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.run import occurrences, sample
from ai.training.insertion.novel import original

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.beyond.run import Writer
    from ai.training.insertion.bases import Base, Selection, Words

CAP = 16_384
LIMIT = 48
SAMPLE = 128


class Change(NamedTuple):
    """One observed interval with its unchanged four surrounding positions."""

    slot: int
    added: Words
    pos: int
    books: int

    def apply(self, base: Words) -> Words:
        """Keep the previous ending as an ordered subsequence."""
        return base[: self.slot] + self.added + base[self.slot :]


class Test(NamedTuple):
    """Count other surroundings observed both with and without this Collection."""

    change: Change
    count: int
    filled: int
    empty: int


def expansions(
    w: Writer, before: Words, after: Words, book: int, used: set[int]
) -> Iterator[tuple[Words, int]]:
    """Look up a joint witness of both flanks, recording the start of the addition."""
    table = w.table
    t = table.text
    left = table.witnesses(before, len(before))
    right = table.witnesses(after, len(after))
    backward = len(left) > len(right)
    for anchor in sample(right if backward else left, CAP):
        for size in (2, 3):
            start = anchor + 1 - (len(after) + size if backward else 0)
            stop = start + size
            if start < len(before) or stop + len(after) > len(t):
                continue
            if backward:
                if tuple(t[start - len(before) : start]) != before:
                    continue
            elif tuple(t[stop : stop + len(after)]) != after:
                continue
            d = tuple(t[start:stop])
            if w.book(start) == book:
                continue
            if (
                used.isdisjoint(d)
                and len(set(d)) == size
                and all(table.words[x].isalpha() for x in d)
                and (len(after) != 1 or w.end_ok(d[-1]))
            ):
                yield d, start


def options(
    w: Writer, last: int, choice: Selection, blocked: set[int], *, terminal: bool
) -> list[Change]:
    """Align at a word pair inside the ending or at the final word and period."""
    b, start = choice.base, choice.slot
    body = (last, *b.body, w.period)
    used = blocked.union(b.body)
    variants: list[Change] = []
    n = len(b.body)
    for i in (n,) if terminal else range(start, n):
        split = i + 1
        size = 3 if terminal else 2
        before = body[split - size : split]
        after = body[split : split + 4 - size]
        choices: dict[Words, dict[int, int]] = defaultdict(dict)
        for added, pos in expansions(w, before, after, b.book, used):
            choices[added].setdefault(w.book(pos), pos)
        for added, books in choices.items():
            if 4 * max(i, n - i) <= 3 * (n + len(added)):
                variants.append(Change(i, added, min(books.values()), len(books)))
    return sorted(variants, key=lambda d: (-d.books, d.pos, d.slot, d.added))


def removable(w: Writer, d: Change, book: int, *, terminal: bool) -> Test:
    """Check other contexts against actual rows, omitting the two donor books."""
    t = w.table.text
    omit = {book, w.book(d.pos)}
    seen: set[Words] = set()
    found: set[Words] = set()
    left = 3 if terminal else 2
    stop = d.pos + len(d.added)
    seen.add(tuple(t[d.pos - left : d.pos]) + tuple(t[stop : stop + 4 - left]))
    filled = empty = -1
    for pos in sample(w.table.witnesses(d.added, len(d.added)), SAMPLE):
        start = pos - len(d.added) + 1
        if start - left < 2 or pos + 4 - left >= len(t):
            continue
        frame = tuple(t[start - left : start]) + tuple(t[pos + 1 : pos + 5 - left])
        if (
            frame in seen
            or (terminal and frame[-1] != w.period)
            or not all(
                w.table.words[x].isalpha() for x in frame[: 3 if terminal else 4]
            )
        ):
            continue
        source = w.book(pos)
        if source in omit:
            continue
        seen.add(frame)
        for other in occurrences(w.table, frame):
            other_book = w.book(other)
            if other_book != source and other_book not in omit:
                found.add(frame)
                if filled < 0:
                    filled, empty = start, other
                break
    return Test(d, len(found), filled, empty)


def choose(
    w: Writer, b: Base, variants: list[Change], *, terminal: bool
) -> tuple[Test, Change] | None:
    """Compare transferred Mobility with literal support at the same slot and width."""
    examined: list[Test] = []
    for d in variants[:LIMIT]:
        if original(w.table, d.apply(b.body)):
            examined.append(removable(w, d, b.book, terminal=terminal))
    if not examined:
        return None
    best = max(examined, key=lambda test: test.count)
    if best.count < 2:
        return None
    control = next(
        test.change
        for test in examined
        if test.change.slot == best.change.slot
        and len(test.change.added) == len(best.change.added)
    )
    return best, control
