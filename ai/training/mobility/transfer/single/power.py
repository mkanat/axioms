"""Exact tests on finite populations of fixed grammatical judgments."""

from __future__ import annotations

from fractions import Fraction
from functools import cache
from math import comb


@cache
def tail(total: int, errors: int, n: int, k: int) -> Fraction:
    """Probability of at least k failures in a uniform draw without replacement."""
    if k <= 0:
        return Fraction(1)
    if k > min(n, errors):
        return Fraction(0)
    return Fraction(
        sum(
            comb(errors, j) * comb(total - errors, n - j)
            for j in range(max(k, n - total + errors), min(n, errors) + 1)
        ),
        comb(total, n),
    )


@cache
def design(total: int, n: int, tests: int, alternative: int) -> tuple[int, Fraction]:
    """Smallest reject count under 5% failure and exact power at the given percent."""
    null = total // 20
    a, b = 0, min(n, null) + 1
    while b - a > 1:
        mid = (a + b) // 2
        if tail(total, null, n, mid) * 20 * tests <= 1:
            b = mid
        else:
            a = mid
    return b, tail(total, (total * alternative + 99) // 100, n, b)
