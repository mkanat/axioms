"""Combinatorial ranking, including radices much larger than machine integers."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from math import comb, prod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence


def require(ok: bool, reason: str) -> None:  # ruff: ignore[boolean-type-hint-positional-argument] - asserted condition
    """Check specifications even when Python is run with optimization enabled."""
    if not ok:
        raise ValueError(reason)


@dataclass(frozen=True, slots=True)
class Digit:
    """Represent one integer in a half-open interval starting at zero."""

    value: int
    size: int

    def __post_init__(self) -> None:
        """Reject invalid digits early."""
        require(0 <= self.value < self.size, "Index outside code space")

    def then(self, other: Digit) -> Digit:
        """Append a less significant digit."""
        return Digit(self.value * other.size + other.value, self.size * other.size)


def join(items: Iterable[Digit]) -> Digit:
    """Combine digits in a balanced tree to limit copies of large integers."""
    digits = list(items)
    if not digits:
        return Digit(0, 1)
    while len(digits) > 1:
        digits = [
            digits[i].then(digits[i + 1]) for i in range(0, len(digits) - 1, 2)
        ] + ([digits[-1]] if len(digits) % 2 else [])
    return digits[0]


def split(value: int, sizes: Sequence[int]) -> list[int]:
    """Undo join given just the digit sizes, most significant first."""
    out = [0] * len(sizes)

    def go(v: int, a: int, b: int) -> None:
        if a == b:
            require(v == 0, "Unused digits")
        elif a + 1 == b:
            require(0 <= v < sizes[a], "Digit out of range")
            out[a] = v
        else:
            mid = (a + b) // 2
            x, y = divmod(v, prod(sizes[mid:b]))
            go(x, a, mid)
            go(y, mid, b)

    go(value, 0, len(sizes))
    return out


def subset(n: int, indices: Sequence[int]) -> Digit:
    """Rank a strictly increasing sequence in colexicographic order."""
    if indices:
        require(
            indices[0] >= 0
            and indices[-1] < n
            and all(x < y for x, y in pairwise(indices)),
            "Not a subset",
        )
    return Digit(
        sum(comb(x, j) for j, x in enumerate(indices, 1)), comb(n, len(indices))
    )


def restore(n: int, count: int, index: int) -> tuple[int, ...]:
    """Unrank a subset by binary searches, even on exponentially large universes."""
    require(0 <= index < comb(n, count), "Invalid subset index")
    out = []
    stop = n
    for j in range(count, 0, -1):
        low, high = j - 1, stop
        while low + 1 < high:
            mid = (low + high) // 2
            if comb(mid, j) <= index:
                low = mid
            else:
                high = mid
        out.append(low)
        index -= comb(low, j)
        stop = low
    return tuple(reversed(out))


def multiset(n: int, values: Sequence[int]) -> Digit:
    """Rank a nondecreasing list by shifting it to a strictly increasing one."""
    return subset(n + len(values) - 1, [x + i for i, x in enumerate(values)])


def restore_multiset(n: int, count: int, index: int) -> tuple[int, ...]:
    """Unrank the shifted subset."""
    return tuple(x - i for i, x in enumerate(restore(n + count - 1, count, index)))


def ones(mask: int) -> Iterable[int]:
    """List the nonzero bit positions from low to high."""
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def bitset(indices: Iterable[int]) -> int:
    """Make a bit mask from distinct positions."""
    return sum(1 << i for i in indices)
