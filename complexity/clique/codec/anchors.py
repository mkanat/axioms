"""Order nonpivot vertices by adjacency to a few anchors after an early stop."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import comb, factorial, perm
from typing import TYPE_CHECKING

from .digits import join, multiset, require, restore_multiset, split
from .matrix import bits, mirror, permute, unpack, upper

if TYPE_CHECKING:
    from .digits import Digit
    from .palette import Graph


def _balanced(total: int, terms: int) -> int:
    """Largest product of positive integers of given sum and length."""
    a, b = divmod(total, terms)
    return int(a ** (terms - b) * (a + 1) ** b)


def charge(n: int, j: int, d: int) -> int:
    """Bound the multiplicities paid when removing j pivots and d anchors."""
    pivots = _balanced(n, j)
    if not d:
        return pivots
    best = 0
    for used in range(d):
        rest = n - j - used
        for groups in range(1, rest // (d - used) + 1):
            loss = min(pivots, _balanced(rest + groups, groups) << used)
            anchors = factorial(used) * perm(rest // groups, d - used)
            best = max(best, loss * anchors)
    return best


def price(n: int, j: int, d: int) -> int:
    """Compute the number of free-graph slots per named prefix, rounded up."""
    require(1 <= j <= n and 0 <= d <= n - j, "Invalid pivot or anchor count")
    rest = n - j - d
    raw = charge(n, j, d) * perm((1 << d) + rest - 1, rest)
    num = raw << (comb(d, 2) + comb(rest, 2))
    return -(-num // factorial(n))


def layout(labels: tuple[int, ...], d: int) -> tuple[int, ...]:
    """Take the d cheapest vertices from the sorted nonpivot labels."""
    counts = Counter(labels)
    choices = sorted(range(len(labels)), key=lambda i: counts[labels[i]])[:d]
    chosen = set(choices)
    return (*choices, *(i for i in range(len(labels)) if i not in chosen))


@dataclass(frozen=True, slots=True)
class Profiles:
    """A list of sizes of the remaining color classes, in order."""

    d: int
    sizes: tuple[int, ...]

    def _masks(self) -> tuple[int, ...]:
        return (*upper(self.d), *(m << self.d for m in upper(sum(self.sizes))))

    def encode(self, graph: Graph) -> tuple[Digit, tuple[int, ...]]:
        """Sort the neighborhoods inside each color, leaving ties arbitrary."""
        order = list(range(self.d))
        items = []
        mask = (1 << self.d) - 1
        for m in self.sizes:
            group = range(len(order), len(order) + m)
            rows = sorted(group, key=lambda v: graph[v] & mask)
            order.extend(rows)
            items.append(multiset(mask + 1, [graph[v] & mask for v in rows]))
        witness = tuple(order)
        raw = bits(permute(graph, witness), self._masks())
        return raw.then(join(items)), witness

    def decode(self, value: int) -> Graph:
        """Place the two induced graphs and the sorted crossing edges."""
        masks = self._masks()
        base = 1 << self.d
        widths = [comb(base + m - 1, m) for m in self.sizes]
        raw = 1 << sum(m.bit_count() for m in masks)
        head, *entries = split(value, [raw, *widths])
        rows = unpack(head, masks)
        i = self.d
        for m, x in zip(self.sizes, entries, strict=True):
            for item in restore_multiset(base, m, x):
                rows[i] |= item
                i += 1
        return tuple(mirror(rows))
