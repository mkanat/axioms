"""Fourth-moment weights for the minimum-degree root of a parity graph."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, pairwise
from math import comb, factorial, prod
from typing import TYPE_CHECKING

from .matrix import mirror, unpack, upper

if TYPE_CHECKING:
    from .joint_degrees import System

POWER = 4
type Kind = tuple[int, int, int, int]


@lru_cache(maxsize=2048)
def _below(n: int, parity: int, limit: int) -> int:
    return sum(comb(n, i) for i in range(parity, min(limit, n + 1), 2))


@lru_cache(maxsize=POWER + 1)
def _internal(s: int) -> tuple[tuple[int, ...], ...]:
    return tuple(
        tuple(row.bit_count() for row in mirror(unpack(i, upper(s))))
        for i in range(1 << comb(s, 2))
    )


def _joint(query: System, limits: tuple[int, ...], size: int) -> int:
    # Permuting rows of the same kind preserves all constraints.
    groups: dict[Kind, list[int]] = {}
    for i, limit in enumerate(limits):
        key = query.rows[i], query.answers[i], query.free >> i & 1, limit
        if limit > 0:
            groups.setdefault(key, []).append(i)
    counts = Counter(
        tuple(sorted(t))
        for t in combinations(
            [key for key, group in groups.items() for _ in group], size
        )
    )
    result = 0
    for kinds, ways in counts.items():
        cuts = {
            i: key[-1] for key, num in Counter(kinds).items() for i in groups[key][:num]
        }
        result += ways * query.count(cuts)
    return result


@dataclass(frozen=True)
class Weight:
    """Delete a vertex of degree d, leaving m vertices and common parity e."""

    m: int
    e: int
    d: int

    def offset(self, label: int) -> int:
        """Disable the degree test on neighbors of the deleted vertex."""
        return self.m if (label ^ self.e) & 1 else 0

    def coefficients(self, known: int) -> tuple[list[int], int]:
        """Compute forward differences at the number already below d."""
        den = 1 << (self.m - 1)
        num = (self.m - self.d) * _below(self.m, self.e, self.d)
        if num < den:
            return [1], 1
        values = [((known + i) * den - num) ** POWER for i in range(POWER + 1)]
        coeffs = []
        while values:
            coeffs.append(values[0])
            values = [b - a for a, b in pairwise(values)]
        return coeffs, num**POWER

    def mass(self, query: System, shifts: tuple[int, ...], known: int) -> Fraction:
        """Sum the weight over the active graph with external degrees fixed."""
        count = query.unrestricted()
        if not count:
            return Fraction(0)
        coeffs, den = self.coefficients(known)
        limits = tuple(self.d - x for x in shifts)
        total = count * coeffs[0]
        for s, coeff in enumerate(coeffs[1:], 1):
            if coeff:
                total += coeff * _joint(query, limits, s)
        return Fraction(total, den)

    def _joint_initial(self, size: int) -> int:
        outside = self.m - size
        total = 0
        ways = comb(self.m - self.d, size)
        for degrees in _internal(size):
            total += ways * prod(
                _below(outside, (x ^ self.e) & 1, self.d - x) for x in degrees
            )
        return total << comb(max(outside - 1, 0), 2)

    def initial(self) -> Fraction:
        """Compute one fixed neighborhood's mass directly by counting stars."""
        coeffs, den = self.coefficients(0)
        return Fraction(
            sum(
                coeff * self._joint_initial(i)
                for i, coeff in enumerate(coeffs[: self.m + 1])
            ),
            den,
        )


def root(m: int, e: int) -> Fraction:
    """Total width over all neighborhoods after dividing out the m! orders."""
    return sum(
        (comb(m, d) * Weight(m, e, d).initial() for d in range(e, m + 1, 2)),
        start=Fraction(0),
    ) / factorial(m)
