"""Rank a multiset of fixed-width binary strings with prescribed XOR."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import comb, prod

from .digits import Digit, require


@lru_cache(maxsize=8192)
def _ordinary(q: int, b: int) -> int:
    return comb(q + b - 1, b)


@lru_cache(maxsize=8192)
def _balanced(q: int, b: int) -> int:
    return 0 if b % 2 or q == 1 else _ordinary(q // 2, b // 2)


def count(width: int, size: int, target: int) -> int:
    """Count multisets by the trivial and nontrivial characters."""
    q = 1 << width
    require(0 <= target < q, "XOR outside the alphabet")
    return (_ordinary(q, size) + (q * int(not target) - 1) * _balanced(q, size)) // q


def _partial(q: int, chosen: list[int], later: list[int], target: int) -> int:
    """Count the lower suffixes with the current split bit still open on later groups."""
    sign = -1 if target & q else 1
    weight = q * int(target % q == 0) - 1
    fixed = prod(_ordinary(q, s) for s in chosen)
    rest = prod(_ordinary(2 * q, s) for s in later)
    mixed = prod(_balanced(2 * q, s) for s in later)
    total = fixed * (rest + sign * mixed)
    if weight and sign == 1:
        total += 2 * weight * mixed * prod(_balanced(q, s) for s in chosen)
    return total // (2 * q)


@dataclass
class Path:
    """Follow either the observed sorted multiset or an integer in its range."""

    items: tuple[int, ...]
    index: int | None
    start: int = 0

    def split(self, groups: dict[int, int], q: int, target: int) -> dict[int, int]:
        """Read one new bit in every group from low prefix to high prefix."""
        fixed: dict[int, int] = {}
        sizes = list(groups.values())
        offset = 0
        for j, (prefix, size) in enumerate(groups.items()):
            high = sum(bool(x & q) for x in self.items[offset : offset + size])
            offset += size
            for t in range(size + 1):
                trial = [*fixed.values(), size - t, t]
                rhs = target ^ (q if t % 2 else 0)
                width = _partial(q, trial, sizes[j + 1 :], rhs)
                found = (
                    t == high if self.index is None else self.index < self.start + width
                )
                if found:
                    require(width > 0, "Empty multiset interval")
                    if t < size:
                        fixed[prefix] = size - t
                    if t:
                        fixed[prefix + q] = t
                    target = rhs
                    break
                self.start += width
            else:
                raise ValueError("No valid multiset split")
        return fixed

    def run(self, width: int, size: int, target: int) -> tuple[int, ...]:
        """Unpack an index or accumulate the rank of a sorted sequence."""
        groups = {0: size}
        for j in reversed(range(width)):
            groups = self.split(groups, 1 << j, target)
        return tuple(v for v, s in groups.items() for _ in range(s))


def rank(width: int, items: tuple[int, ...]) -> Digit:
    """Rank a nondecreasing sequence within its XOR class."""
    target = 0
    for item in items:
        target ^= item
    path = Path(items, None)
    size = count(width, len(items), target)
    require(path.run(width, len(items), target) == items, "Invalid multiset")
    return Digit(path.start, size)


def restore(width: int, size: int, target: int, index: int) -> tuple[int, ...]:
    """Recover the unique sequence at a given rank in the XOR class."""
    require(0 <= index < count(width, size, target), "Invalid multiset index")
    return Path((), index).run(width, size, target)
