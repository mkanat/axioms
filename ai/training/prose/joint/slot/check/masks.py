"""Independently verify all signed positions by reading the pilot paragraph text."""

from __future__ import annotations

from functools import lru_cache
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.slot.check.pilot import WORK, read
from ai.training.prose.joint.slot.check.replay import Book
from ai.training.prose.joint.slot.check.scores import records, seen

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.training.prose.joint.slot.check.replay import Sequence

type Pair = Callable[[int, int, int], bool]
MASK = Struct("<4I")


def positions(book: Book) -> Pair:
    """Inspect every intervening Mass as well as both endpoints."""

    @lru_cache(maxsize=50000)
    def available(a: int, b: int, d: int) -> bool:
        left = book.count(a) <= book.count(b)
        for p in book.posts[a if left else b]:
            i = p if left else p - d
            if i < 2:
                continue
            chunk = book.text[i : i + d + 1]
            if chunk[0] == a and chunk[-1] == b and 0 not in chunk:
                return True
        return False

    return available


def mask(book: Book, pair: Pair, q: Sequence, f: int) -> int:
    """Encode nearest-first positions, reversing order before mapping back."""
    if not f:
        return 0
    same = [pair(u, f, d) for d, u in enumerate(reversed(q), 1)]
    reverse = [pair(f, u, d) for d, u in enumerate(reversed(q), 1)]
    reordered = (q[-1], *q[:-1])
    new = [pair(u, f, d) for d, u in enumerate(reordered, 1)]
    original = [new[0], *reversed(new[1:])]
    bits = 4096 * seen(book, (*q, f))
    if len(q) >= 2 and seen(book, (*q[-2:], f)):
        bits |= 8192
    for shift, values in zip((0, 4, 8), (same, reverse, original), strict=True):
        bits |= sum(int(value) << (index + shift) for index, value in enumerate(values))
    return bits


def check() -> None:
    """Compare all three signed masks for every eligible opening."""
    book = Book(read("train", {"": 0}))
    pair = positions(book)
    result = bytearray()
    for row in records().values():
        a = row.votes["exact"].mass
        b = row.votes["every"].mass if a else 0
        c = row.votes["other"].mass
        if a or c:
            end = row.query.donor + 1
            q = book.text[end - row.query.d + 1 : end]
            result.extend(
                MASK.pack(
                    row.query.number, *(mask(book, pair, q, f) for f in (a, b, c))
                )
            )
    if result != (WORK / "pilot.signed").read_bytes():
        raise ValueError("Saved masks disagree with direct occurrence checks")
    print(len(result) // MASK.size, "signed position records matched")


if __name__ == "__main__":
    check()
