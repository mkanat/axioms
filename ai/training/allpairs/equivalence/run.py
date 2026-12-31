"""Enumerate finite bags of strings and compare encodings of their positions."""

from __future__ import annotations

from collections import Counter
from functools import reduce
from itertools import combinations_with_replacement, product
from math import comb
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Cell = tuple[str, str, int]
type Triple = tuple[str, str, str, int, int]
type PairRow = tuple[str, str, int, int, int, str]


def witnesses(rows: Iterable[str]) -> Iterator[PairRow]:
    """Index a row by the two Masses, its number, the origin and the marked offset."""
    for r, row in enumerate(rows):
        for j, b in enumerate(row):
            for i, a in enumerate(row):
                yield a, b, r, j, i - j, row


def pairs(rows: Iterable[str]) -> Counter[Cell]:
    """Count offsets in the paper's matrix."""
    return Counter((a, b, d) for a, b, _, _, d, _ in witnesses(rows))


def triples(rows: Iterable[str]) -> Counter[Triple]:
    """Count each third symbol at signed offsets from A and B."""
    return Counter(
        (a, b, c, t - j - d, t - j)
        for a, b, _, j, d, row in witnesses(rows)
        for t, c in enumerate(row)
    )


def decode_counts(counts: Counter[Cell]) -> str:
    """Invert all signed pair counts for one nonempty row."""
    suffix: Counter[tuple[int, str]] = Counter()
    for (a, _, d), count in counts.items():
        suffix[(d, a)] += count
    alphabet = sorted({a for a, _, _ in counts})
    return "".join(
        a
        for x in range(max(d for _, _, d in counts) + 1)
        for a in alphabet
        if suffix[(x, a)] > suffix[(x + 1, a)]
    )


def decode_triples(keys: Iterable[Triple]) -> str:
    """Invert the support of third-symbol counts for one nonempty row."""
    cells = set(keys)
    span = max(v - u for _, _, _, u, v in cells)
    positions = {v: c for _, _, c, u, v in cells if v - u == span}
    return "".join(positions[t] for t in range(span + 1))


def intervals(rows: Iterable[str]) -> Counter[str]:
    """Extract the consecutive offsets from every order of the hierarchy."""
    return Counter(
        row[start:stop]
        for row in rows
        for start in range(len(row))
        for stop in range(start + 1, len(row) + 1)
    )


def decode_bag(counts: Counter[str]) -> Counter[str]:
    """Peel off the longest rows and all their contributions, including overlaps."""
    remaining = counts.copy()
    found: Counter[str] = Counter()
    for row in sorted(counts, key=len, reverse=True):
        copies = remaining[row]
        if copies:
            found[row] = copies
            for part, n in intervals([row]).items():
                remaining[part] -= n * copies
    return found


def binary(length: int) -> list[str]:
    """Generate all rows in lexicographic order."""
    return ["".join(chars) for chars in product("ab", repeat=length)]


def shifted(order: int, parity: int) -> list[str]:
    """One side of the minimal collision for relative counts."""
    return [
        row
        for row in binary(order + 1)
        if row[0] != row[-1] and row[:-1].count("b") % 2 == parity
    ]


def distinct[K](columns: list[Counter[K]], size: int, *, support: bool) -> int:
    """Count distinct signatures without storing a Counter per bag."""
    keys = set().union(*(column.keys() for column in columns))
    # A cell occurs at most once per origin, even with repeated Masses.
    largest = size * max(max(column.values()) for column in columns)
    width = 1 if support else largest.bit_length()
    codes = [
        sum(
            (1 if support else column[key]) << (index * width)
            for index, key in enumerate(keys)
            if key in column
        )
        for column in columns
    ]
    bags = combinations_with_replacement(codes, size)
    if support:
        return len({reduce(int.__or__, bag) for bag in bags})
    return len({sum(bag) for bag in bags})


def report(length: int, size: int) -> None:
    """Enumerate all bags with the given row length and number of rows."""
    rows = binary(length)
    two = [pairs([row]) for row in rows]
    three = [triples([row]) for row in rows]
    print(
        length,
        size,
        distinct(two, size, support=True),
        distinct(two, size, support=False),
        distinct(three, size, support=True),
        distinct(three, size, support=False),
        comb(len(rows) + size - 1, size),
    )


if __name__ == "__main__":
    print("length size pair-set pair-count triple-set triple-count intact")
    for n in range(1, 9):
        report(n, 1)
    for n, m in ((3, 2), (3, 4), (4, 4), (4, 8)):
        report(n, m)
