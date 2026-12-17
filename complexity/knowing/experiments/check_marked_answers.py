"""Run the finite checks for the oracle masks, advice and testing schedule."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from math import isqrt

from .check import equal, require
from .marked_answers import (
    HALF,
    POLYNOMIAL,
    answer_row,
    best_one_bit,
    grover,
    miss,
    quotas,
    times,
)
from .priority_windows import START, build, choose

FIELD_WIDTH = 2
MIN_SEARCH = 4
HORIZON = 2
SAMPLES = 6


def correlations() -> None:
    """Check every pair, including both possible answers on the last bit."""
    pairs = 0
    for n in POLYNOMIAL:
        size = 1 << n
        for a in range(1, size):
            equal({times(n, x, a) for x in range(size)}, set(range(size)))
        rows = [answer_row(n, w) for w in range(1 << (n * n))]
        length = 2 * size * size
        for v in rows:
            equal(v.bit_count(), length // 2)
        high = 0
        for v, w in combinations(rows, 2):
            corr = length - 2 * (v ^ w).bit_count()
            require(0 <= size * corr <= length * (n - 1))
            high = max(high, corr)
            pairs += 1
        equal(Fraction(high, length), Fraction(n - 1, size))
    print("Pairwise correlations", pairs)


def advice() -> None:
    """Choose a bit with knowledge of the marker before seeing the input."""
    optima = tuple(best_one_bit(FIELD_WIDTH, q) for q in range(5))
    equal({count for count, _ in optima}, {1 << 15})
    answers = [s for _, s in optima]
    equal(answers, [Fraction(k, 64) for k in (46, 52, 58, 63, 64)])
    print("One bit on 16 words, optima for zero to four probes", *answers)


def menus() -> None:
    """Check worst cases for each split and for menus of up to four entries."""
    count = tested = 0
    for d in range(1, 65):
        for r, q in product(range(d + 1), repeat=2):
            a, b = miss(r, d - r, q)
            equal(a, b)
            require(0 <= a <= max(0, HALF - Fraction(q, d)))
            if 2 * r == d and 2 * q <= d:
                equal(a, HALF - Fraction(q, d))
            count += 1
    for k in range(1, 5):
        for qs in product(range(7), repeat=k):
            for d in (3, 8, 80, 1001):
                bias, groups = quotas(d, qs)
                require(sum(groups) >= d)
                for q, size in zip(qs, groups, strict=True):
                    require(q >= size * bias)
                tested += 1
    print("Splits", count, "unequal menus", tested)


def amplitudes() -> None:
    """Check measurement shifts and a fixed number of iterations near sqrt(d)."""
    count = 0
    for d in range(2, 129):
        empty = Fraction(1, d)
        for q in range(1 + isqrt(d)):
            change = grover(d, q) - empty
            require(change**2 <= Fraction(16 * q**2, d))
            count += 1
        if d >= MIN_SEARCH:
            require(grover(d, isqrt(d // 2)) >= Fraction(3, 5))
    print("Phase query checks", count)


def scans() -> None:
    """Try all 2^18 calendars on three requests. Contrast the first bid with the scan."""
    days = range(START + 1, START + 1 + SAMPLES)
    subsets = [
        tuple(n for j, n in enumerate(days) if (a >> j) & 1)
        for a in range(1 << SAMPLES)
    ]
    calendars = fixes = 0
    for offers in product(subsets, repeat=3):
        paid = set[int]()
        s = START
        while s < days.stop - 1:
            candidate = choose(offers, paid, s, HORIZON)
            first = next(
                (i for i, x in enumerate(offers) if i not in paid and s + 1 in x), None
            )
            if candidate is None:
                equal(first, None)
                s += 1
                continue
            i, n = candidate
            require(
                first is not None and i <= first and i not in paid and n in offers[i]
            )
            if i != first:
                fixes += 1
            for j in range(i):
                require(j in paid or all(k <= s or k > n + HORIZON for k in offers[j]))
            paid.add(i)
            s = n + HORIZON
        calendars += 1
    print("Calendars", calendars, "priority changes", fixes)


def selection() -> None:
    """Check the two preemptions at row nine and the return at row eighteen."""
    history, paid, pending = build(
        ((12,), (10,), (9, 18), (17,), (21,), (28,), (30,)), 33
    )
    equal(paid, ((0, 12), (2, 18), (4, 21), (5, 28)))
    equal(pending, 4)
    print("Committed rows", len(history), "jumps", paid, "nonzero risk after", pending)


def main() -> None:
    """Run the small exact cases."""
    correlations()
    advice()
    menus()
    amplitudes()
    scans()
    selection()


if __name__ == "__main__":
    main()
