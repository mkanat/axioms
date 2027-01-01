"""Exact binomial inference for independent draws with replacement and fixed labels."""

from __future__ import annotations

from decimal import Decimal
from itertools import islice
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

# Split 5% family error between three populations and two tails.
_TAIL = Decimal("0.05") / 6


def _cdf(n: int, p: Decimal) -> Iterator[Decimal]:
    """Yield P(X <= k) for k from zero to n, avoiding underflow at k = 0."""
    q = 1 - p
    mass = total = q**n
    yield total
    for k in range(1, n + 1):
        mass = mass * (n - k + 1) * p / (k * q)
        total += mass
        yield total


def _lower(n: int, k: int) -> float:
    """Find p where P(X >= k) equals the allocated tail probability."""
    if not k:
        return 0.0
    lo, hi = Decimal(0), Decimal(1)
    for _ in range(60):
        mid = (lo + hi) / 2
        if _at_most(n, mid, k - 1) > 1 - _TAIL:
            lo = mid
        else:
            hi = mid
    return float(lo)


def _at_most(n: int, p: Decimal, k: int) -> Decimal:
    if k < 0:
        return Decimal(0)
    return next(islice(_cdf(n, p), k, None))


def interval(n: int, k: int) -> tuple[float, float]:
    """Return equal-tailed Clopper-Pearson limits for k events in n draws."""
    if not 0 <= k <= n or not n:
        raise ValueError("Expected n > 0 and 0 <= k <= n")
    return _lower(n, k), 1 - _lower(n, n - k)


def design(n: int) -> tuple[int, float, int, float]:
    """Return minimum failures, power at 10%, maximum nonpasses, power at 1%."""
    if n <= 0:
        raise ValueError("Expected n > 0")
    minimum, maximum = n + 1, -1
    for k, cumulative in enumerate(_cdf(n, Decimal("0.05"))):
        if cumulative <= _TAIL:
            maximum = k
        if 1 - cumulative < _TAIL:
            minimum = k + 1
            break
    reject = 1 - _at_most(n, Decimal("0.10"), minimum - 1)
    support = _at_most(n, Decimal("0.01"), maximum)
    return minimum, float(reject), maximum, float(support)
