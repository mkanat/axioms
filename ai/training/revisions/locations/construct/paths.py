"""Keep every greatest ordered alignment and all supported insertion counts."""

from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict
from typing import NamedTuple

type Text = tuple[int, ...]
type Pair = tuple[int, int]
type Chain = tuple[Pair, ...]
type Levels = tuple[Chain, ...]


class Support(NamedTuple):
    """Two extreme paths, the jointly attainable counts and the local alternatives."""

    first: Chain
    last: Chain
    mandatory: set[int]
    optional: set[int]
    options: tuple[set[Text], ...]


def heights(x: Text, y: Text) -> dict[Pair, int]:
    """For every equal pair, find the greatest chain ending exactly there."""
    positions: dict[int, list[int]] = defaultdict(list)
    for j in reversed(range(len(y))):
        positions[y[j]].append(j)
    ends: list[int] = []
    result: dict[Pair, int] = {}
    for i, word in enumerate(x):
        # Descending j prevents reuse of this i. The least ending coordinate
        # at each length is sufficient to test extension of a shorter chain.
        for j in positions.get(word, []):
            slot = bisect_left(ends, j)
            if slot == len(ends):
                ends.append(j)
            else:
                ends[slot] = j
            result[(i, j)] = slot + 1
    return result


def levels(x: Text, y: Text) -> Levels:
    """Retain a pair iff its best prefix and suffix join to a greatest chain."""
    front = heights(x, y)
    back = heights(x[::-1], y[::-1])
    size = max(front.values(), default=0)
    layers: list[list[Pair]] = [[] for _ in range(size)]
    for (i, j), prefix in front.items():
        suffix = back[(len(x) - i - 1, len(y) - j - 1)]
        if prefix + suffix == size + 1:
            layers[prefix - 1].append((i, j))
    return tuple(tuple(sorted(layer)) for layer in layers)


def extremes(layers: Levels, m: int, n: int) -> tuple[Chain, Chain]:
    """Walk the complete retained paths from each end, breaking ties lexically."""
    a = b = -1
    first = []
    for layer in layers:
        a, b = next((i, j) for i, j in layer if i > a and j > b)
        first.append((a, b))
    a, b = m, n
    last = []
    for layer in reversed(layers):
        a, b = next((i, j) for i, j in reversed(layer) if i < a and j < b)
        last.append((a, b))
    return tuple(first), tuple(reversed(last))


def expand(bits: int) -> set[int]:
    """Translate every attainable count from a bit to its integer index."""
    result = set()
    while bits:
        k = bits & -bits
        result.add(k.bit_length() - 1)
        bits ^= k
    return result


def analyze(x: Text, y: Text) -> Support:
    """Union whole path totals at each endpoint without mixing incompatible gaps."""
    layers = levels(x, y)
    start, end = (-1, -1), (len(x), len(y))
    previous = {start: (1, 1)}
    options: tuple[set[Text], ...] = tuple(set() for _ in range(len(y) + 1))
    for layer in (*layers, (end,)):
        current: dict[Pair, tuple[int, int]] = {}
        for i, j in layer:
            fixed = flexible = 0
            for (a, b), (required, optional) in previous.items():
                if a >= i or b >= j:
                    continue
                if j == b + 1:
                    width = i - a - 1
                    options[j].add(x[a + 1 : i])
                else:
                    width = 0
                    for gap in range(b + 1, j + 1):
                        options[gap].add(())
                fixed |= required << width
                flexible |= optional | (optional << width)
            if not fixed or not flexible:
                raise ValueError("A retained pair has no preceding path")
            current[(i, j)] = fixed, flexible
        previous = current
    fixed, flexible = previous[end]
    return Support(
        *extremes(layers, len(x), len(y)), expand(fixed), expand(flexible), options
    )
