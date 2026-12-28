"""Bound the number of answers forced by two simple questions, regardless of signs."""

from __future__ import annotations

from collections import Counter
from functools import cache
from itertools import combinations, product, starmap
from math import gcd
from typing import TYPE_CHECKING

from ai.inference.collections.decisions import simple

if TYPE_CHECKING:
    from ai.inference.collections.decisions import Participant, Question

type Vector = tuple[int, ...]
type Pair = tuple[Vector, Vector]

EDGES = tuple(combinations(range(4), 2))
COMPARE = tuple(
    sorted(
        combinations(range(6), 2),
        key=lambda p: set(EDGES[p[0]]).isdisjoint(EDGES[p[1]]),
    )
)


def mark(p: Participant) -> Vector:
    """Return twice the contributions after fixing A at zero."""
    a, b = (p, p) if isinstance(p, int) else p
    return tuple(int(a == i) + int(b == i) for i in (1, 2, 3))


def factors(q: Question) -> Pair:
    """Express the test as the product of two rows on a line."""
    left, judge, right = map(mark, q)
    return (
        tuple(a - r for a, r in zip(left, right, strict=True)),
        tuple(2 * j - a - r for a, j, r in zip(left, judge, right, strict=True)),
    )


def cross(a: Vector, b: Vector) -> Vector:
    """Find a common perpendicular, or zero in the dependent case."""
    x, y, z = a
    u, v, w = b
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def evaluate(p: Pair, x: Vector) -> int:
    """Evaluate a comparison on an auxiliary line."""
    return dot(p[0], x) * dot(p[1], x)


def dot(a: Vector, b: Vector) -> int:
    """Return the scalar product."""
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


@cache
def differences(v: Vector) -> Vector:
    """Compare the six squared lengths, with individual questions first."""
    y = (0, *v)
    d = [(y[i] - y[j]) ** 2 for i, j in EDGES]
    return tuple(d[i] - d[j] for i, j in COMPARE)


def within_bounds(rows: list[Vector]) -> bool:
    """Check for enough questions with opposite strict witnesses."""
    flip = [min(values) < 0 < max(values) for values in zip(*rows, strict=True)]
    individual, total = sum(flip[:12]), sum(flip)
    return individual >= 3 and total >= 4 and (individual, total) != (3, 4)


@cache
def grid(p: Pair) -> dict[Vector, int]:
    """Evaluate on a small set of auxiliary coordinates."""
    return {x: evaluate(p, x) for x in product(range(-4, 5), repeat=3) if x > (0, 0, 0)}


def supplement(p: Pair, q: Pair, rows: list[Vector]) -> bool:
    """Try two perpendicular coordinates whose contributions cancel both tests."""
    a, b = grid(p), grid(q)
    by_slope: dict[tuple[int, int], list[Vector]] = {}
    for x, first in a.items():
        second = b[x]
        if not first and not second:
            continue
        g = gcd(first, second)
        u, v = first // g, second // g
        for y in by_slope.get((-u, -v), []):
            h = gcd(a[y], b[y])
            more = tuple(
                h * i + g * j
                for i, j in zip(differences(x), differences(y), strict=True)
            )
            if within_bounds([*rows, more]):
                return True
        by_slope.setdefault((u, v), []).append(x)
    return False


def check(p: Pair, q: Pair) -> str:
    """Apply the four tests in first_two.md."""
    lines = list(starmap(cross, product(p, q)))
    if (0, 0, 0) in lines:
        return "dependent"
    if all(cross(v, lines[0]) == (0, 0, 0) for v in lines):
        if len({0, *lines[0]}) == 4:
            raise ValueError("Unexpected distinct line", p, q)
        return "common line"
    rows = [differences(x) for x in lines]
    if within_bounds(rows):
        return "opposite answers"
    if supplement(p, q, rows):
        return "two coordinates"
    raise ValueError("No witnesses found", p, q)


def main() -> None:
    """Check all distinct pairs of simple questions on four Entities."""
    tests = list(map(factors, simple(4)))
    result = Counter(starmap(check, combinations(tests, 2)))
    print(len(tests), "tests,", result.total(), "pairs")
    for key in sorted(result):
        print(key, result[key])


if __name__ == "__main__":
    main()
