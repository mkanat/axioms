"""Rank sorted neighborhood counts without enumerating the possible profiles."""

from __future__ import annotations

from functools import lru_cache
from itertools import accumulate, starmap
from math import comb, prod

from .digits import Digit, bitset, join, ones, require, restore, split, subset

type Row = tuple[int, ...]
type Profile = tuple[int, ...]


def _bags(moments: list[int], *, strict: bool) -> int:
    """Use Newton's identities on power sums indexed from 1."""
    values = [1]
    for i in range(1, len(moments)):
        total = sum(
            (-term if strict and j % 2 == 0 else term)
            for j in range(1, i + 1)
            for term in (moments[j] * values[i - j],)
        )
        values.append(total // i)
    return values[-1]


@lru_cache(maxsize=4096)
def _tails(n: int, j: int) -> tuple[int, ...]:
    """Return the suffix sums of the j-th powers of the binomial weights."""
    return tuple(
        reversed(
            tuple(accumulate((comb(n, i) ** j for i in range(n, -1, -1)), initial=0))
        )
    )


class Book:
    """Represent m ordered rows with free edge choices inside each profile."""

    def __init__(self, sizes: tuple[int, ...], m: int, *, strict: bool) -> None:
        """Precompute one-dimensional suffix weights for the row lengths."""
        self.sizes = sizes
        self.m = m
        self.strict = strict
        self.radices = tuple(s + 1 for s in sizes)
        self.limit = prod(self.radices)
        self.powers = [tuple(_tails(n, j) for j in range(1, m + 1)) for n in sizes]
        parts = [[1] * m]
        for tables in reversed(self.powers):
            parts.append([p * w[0] for p, w in zip(parts[-1], tables, strict=True)])
        self.parts = list(reversed(parts))
        self.size = _bags([0, *self.parts[0]], strict=strict)

    def _before(self, label: Profile, count: int) -> int:
        """Count lists whose first profile is at least label, including ties."""
        total = [0] * count
        factors = [1] * count
        for i, x in enumerate(label):
            for j in range(count):
                weights = self.powers[i][j]
                total[j] += factors[j] * weights[x + 1] * self.parts[i + 1][j]
                factors[j] *= weights[x] - weights[x + 1]
        return _bags(
            [0, *(x + y for x, y in zip(total, factors, strict=True))],
            strict=self.strict,
        )

    def tail(self, lower: int, count: int) -> int:
        """Count sorted lists in a lexicographic suffix of profile space."""
        if count == 0:
            return 1
        if lower >= self.limit:
            return 0
        return self._before(tuple(split(lower, self.radices)), count)

    def locate(self, rank: int, count: int) -> tuple[Profile, int]:
        """Find the bucket counting down from the top of the profile order."""
        prefix = []
        high = [0] * count
        factors = [1] * count
        for i, size in enumerate(self.sizes):
            lo, hi = 0, size + 1
            while lo + 1 < hi:
                mid = (lo + hi) // 2
                moments = [
                    high[j] + factors[j] * self.powers[i][j][mid] * self.parts[i + 1][j]
                    for j in range(count)
                ]
                if _bags([0, *moments], strict=self.strict) > rank:
                    lo = mid
                else:
                    hi = mid
            prefix.append(lo)
            for j in range(count):
                w = self.powers[i][j]
                high[j] += factors[j] * w[lo + 1] * self.parts[i + 1][j]
                factors[j] *= w[lo] - w[lo + 1]
        tail = _bags(
            [0, *(x + y for x, y in zip(high, factors, strict=True))],
            strict=self.strict,
        )
        return tuple(prefix), tail - 1 - rank

    def _index(self, label: Profile) -> int:
        value = 0
        for x, d in zip(label, self.radices, strict=True):
            value = value * d + x
        return value

    def encode(self, rows: list[Row]) -> Digit:
        """Rank rows with nondecreasing profiles, or increasing for strict codes."""
        require(len(rows) == self.m, "Wrong number of rows")
        value = lower = 0
        space = self.size
        for i, row in enumerate(rows):
            p = tuple(x.bit_count() for x in row)
            current = self._index(p)
            require(lower <= current, "Profile order violated")
            within = join(
                subset(n, tuple(ones(x))) for n, x in zip(self.sizes, row, strict=True)
            )
            value += space - self._before(p, self.m - i)
            lower = current + self.strict
            space = self.tail(lower, self.m - i - 1)
            value += within.value * space
        return Digit(value, self.size)

    def decode(self, value: int) -> list[Row]:
        """Recover all the actual subsets, including the order of ties."""
        require(0 <= value < self.size, "Invalid profile index")
        rows = []
        space = self.size
        for count in range(self.m, 0, -1):
            label, offset = self.locate(space - 1 - value, count)
            lower = self._index(label) + self.strict
            space = self.tail(lower, count - 1)
            index, value = divmod(offset, space)
            radices = list(starmap(comb, zip(self.sizes, label, strict=True)))
            ranks = split(index, radices)
            rows.append(
                tuple(
                    bitset(restore(n, x, a))
                    for n, x, a in zip(self.sizes, label, ranks, strict=True)
                )
            )
        return rows
