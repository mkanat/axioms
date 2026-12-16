"""The matching record in §11, using only the strict questions of §12."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from . import matching
from .books import FREE, TRUE
from .depth import Builder

if TYPE_CHECKING:
    from .books import Pins
    from .depth import Form


def threshold(n: int) -> int:
    """Maximum area of a Hall rectangle with sides summing to n+1."""
    return (n + 1) ** 2 // 4


def _expressions(n: int) -> list[Form]:
    """Write the n squared entries and then both sets of prefix flags."""
    width = n - 1
    entries: list[Form] = []
    for i in range(n):
        for j in range(n):
            if i < width and j < width:
                entry = Counter({1 + i * width + j: 1})
            elif j < width:
                entry = Counter({0: 1})
                entry.subtract(1 + k * width + j for k in range(width))
            elif i < width:
                entry = Counter({0: 1})
                entry.subtract(1 + i * width + k for k in range(width))
            else:
                entry = Counter({0: 2 - n})
                entry.update(range(1, width**2 + 1))
            entries.append(entry)
    for edges, flags in matching.lines(n):
        current: Form = Counter()
        for edge, _ in zip(edges[:-1], flags, strict=True):
            current.update(entries[edge - 1])
            entries.append(current.copy())
    return entries


def prepare(n: int, coefficient: int) -> Builder:
    """Activate one different test per sign, leaving every free position untouched."""
    if n < 1 or coefficient < 0:
        raise ValueError("Expected positive side and nonnegative coefficient")
    tree = Builder(1 + (n - 1) ** 2)
    tree.add(Counter({0: 1}))
    for j, expr in enumerate(_expressions(n)):
        if j < n * n:
            tree.add(expr)
        bad = Counter({i: coefficient * w for i, w in expr.items()})
        negative = Counter({0: 1})
        negative.subtract(bad)
        tree.add(negative, optional=True)
        positive = Counter({0: 1 - coefficient})
        positive.update(bad)
        tree.add(positive, optional=True)
    return tree


def charges(pins: Pins) -> tuple[int, ...]:
    """Use the negative test before the positive test within each target."""
    if not all(1 <= pin <= FREE for pin in pins):
        raise ValueError("One sign at most per target")
    return tuple(2 * j + int(p == TRUE) for j, p in enumerate(pins) if p != FREE)


def completion(n: int, coefficient: int, solution: int) -> list[int]:
    """Scores for the data individuals when a matching is given."""
    return [
        n * (1 + coefficient),
        *(
            1 + n * coefficient * ((solution >> (i * n + j)) & 1)
            for i in range(n - 1)
            for j in range(n - 1)
        ),
    ]
