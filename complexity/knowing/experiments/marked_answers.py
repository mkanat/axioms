"""Finite answer patterns, budgets for a classical advice string and a phase query."""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from .check import equal, require

# Binary fields of orders 2, 4 and 8, including the monic leading term.
POLYNOMIAL = {1: 0b11, 2: 0b111, 3: 0b1011}
HALF = Fraction(1, 2)


def times(n: int, u: int, v: int) -> int:
    """Compute a product modulo the chosen irreducible polynomial."""
    out = 0
    while v:
        if v & 1:
            out ^= u
        u <<= 1
        if u >> n:
            u ^= POLYNOMIAL[n]
        v >>= 1
    return out


def answer_row(n: int, w: int) -> int:
    """Pack the 2^(2n+1) answers for one marker, with the final bit varying fastest."""
    size = 1 << n
    mask = size - 1
    out = 0
    for u in range(size):
        value = 0
        for i in reversed(range(n)):
            value = times(n, u, value) ^ ((w >> (n * i)) & mask)
        for v, z in product(range(size), range(2)):
            yes = (v & value).bit_count() ^ z
            out |= (yes & 1) << (2 * (size * u + v) + z)
    return out


def columns(n: int) -> tuple[int, ...]:
    """Transpose a small answer table to count the optima for arbitrary advice."""
    r = tuple(answer_row(n, w) for w in range(1 << (n * n)))
    width = 1 << (2 * n + 1)
    return tuple(
        sum(((x >> i) & 1) << w for w, x in enumerate(r)) for i in range(width)
    )


def best_one_bit(n: int, budget: int) -> tuple[int, Fraction]:
    """Enumerate all advice maps up to exchanging the names of the two groups.

    For a fixed group and input, test candidates from the smaller class.
    On the all-negative path no other deterministic strategy can improve
    more than one prediction per probe. Randomization is a mixture.
    """
    count = 1 << (n * n)
    answers = columns(n)
    groups = 1 << (count - 1)
    universe = (1 << count) - 1
    best = 0
    for mask in range(groups):
        hits = 0
        for group in (mask, mask ^ universe):
            size = group.bit_count()
            for x in answers:
                r = (x & group).bit_count()
                hits += min(size, budget + max(r, size - r))
        best = max(hits, best)
    return groups, Fraction(best, len(answers) * count)


def miss(r: int, s: int, q: int) -> tuple[Fraction, Fraction]:
    """Exact failure probabilities on a positive and a negative candidate."""
    if min(r, s) <= q:
        return Fraction(), Fraction()
    zero = Fraction(r * (s - q), r * (s - q) + s * (r - q))
    return zero * Fraction(r - q, r), (1 - zero) * Fraction(s - q, s)


def quotas(words: int, budgets: tuple[int, ...]) -> tuple[Fraction, tuple[int, ...]]:
    """Guarantee a bias with individual budgets and pay for the lost fractions."""
    require(words > 0 and budgets and min(budgets) >= 0)
    a = min(HALF, Fraction(sum(budgets), words + len(budgets)))
    if not a:
        return a, (words, *(0 for _ in budgets[1:]))
    sizes = tuple(q // a for q in budgets)
    require(sum(sizes) >= words)
    return a, sizes


def grover(size: int, rounds: int) -> Fraction:
    """Exact two-amplitude state, in units of 1/sqrt(size).

    Flip the marked phase, then reflect about the mean amplitude.
    The no-mark run stays uniform at every step.
    """
    a = b = Fraction(1)
    for _ in range(rounds):
        avg = ((size - 1) * b - a) / size
        a, b = 2 * avg + a, 2 * avg - b
        equal(a * a + (size - 1) * b * b, size)
    return a * a / size
