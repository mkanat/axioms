"""Store graphs where the parity probes stop after separating two classes."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import TYPE_CHECKING

from . import parity_graphs, xor_multisets
from .digits import Digit, require, split
from .matrix import bits, mirror, permute, unpack, upper
from .parity_graphs import Parity

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .palette import Graph


@lru_cache(maxsize=512)
def _parity(n: int, e: int) -> Parity:
    return Parity(n, e)


@dataclass(frozen=True)
class Parts:
    """Sizes a ≥ b, whole-graph parity p on the large part and two internal parities."""

    a: int
    b: int
    p: int
    left: int
    right: int

    @property
    def target(self) -> int:
        """Required XOR of all truncated columns."""
        return (self.p ^ self.left) * ((1 << (self.a - 1)) - 1)

    @property
    def sizes(self) -> tuple[int, int, int]:
        """Radices of the three blocks."""
        return (
            _parity(self.a, self.left).size,
            xor_multisets.count(self.a - 1, self.b, self.target),
            parity_graphs.raw(self.b),
        )

    @property
    def size(self) -> int:
        """Number of indices allotted to these parameters."""
        a, b, c = self.sizes
        return a * b * c

    def save(self, graph: Graph) -> tuple[Digit, tuple[int, ...]]:
        """Store A, then the cross edges as a multiset, then B in that order."""
        mask = (1 << self.a) - 1
        induced = tuple(x & mask for x in graph[: self.a])
        left, first = _parity(self.a, self.left).save(induced)
        other = tuple(range(self.a, self.a + self.b))
        changed = permute(graph, first + other)
        columns = {i: changed[i] & (mask >> 1) for i in other}
        last = tuple(sorted(other, key=columns.__getitem__))
        cross = xor_multisets.rank(self.a - 1, tuple(columns[i] for i in last))
        order = first + last
        inside = tuple((x >> self.a) for x in permute(graph, order)[self.a : -1])
        right = bits(inside, upper(self.b - 1))
        code = left.then(cross).then(right)
        require(code.size == self.size, "Wrong XOR class")
        return code, order

    def load(self, index: int) -> Graph:
        """Fill each missing edge by the known row or column parity."""
        x, y, z = split(index, self.sizes)
        first = _parity(self.a, self.left).load(x)
        cols = xor_multisets.restore(self.a - 1, self.b, self.target, y)
        half = unpack(z, upper(self.b - 1))
        second = parity_graphs.extend(tuple(mirror(half)), self.right)
        body = []
        for column, row in zip(cols, second, strict=True):
            high = 1 ^ self.p ^ self.right ^ (column.bit_count() & 1)
            body.append((row << self.a) | (high << (self.a - 1)) | column)
        return tuple(mirror([*first, *body]))


def parts(n: int) -> Iterator[Parts]:
    """Enumerate only feasible sizes and parities, putting evens first on ties."""
    for b in range(1, n // 2 + 1):
        a = n - b
        for p, left, right in product(range(2), repeat=3):
            if (p and a == b) or (a * left) % 2 or (b * right) % 2:
                continue
            if (a * p + b * (1 - p)) % 2 == 0:
                yield Parts(a, b, p, left, right)


def size(n: int) -> int:
    """Sum all allocated two-class intervals."""
    return sum(part.size for part in parts(n))


def save(graph: Graph) -> tuple[Digit, tuple[int, ...]]:
    """Order the two classes, recording the ordering only for the caller."""
    n = len(graph)
    blocks = [
        tuple(i for i, r in enumerate(graph) if r.bit_count() % 2 == e) for e in (0, 1)
    ]
    p = int(len(blocks[1]) > len(blocks[0]))
    order = blocks[p] + blocks[1 - p]
    a = len(blocks[p])
    require(0 < a < n, "Only one degree parity")
    arranged = permute(graph, order)
    left = (arranged[0] % (1 << a)).bit_count() % 2
    right = (arranged[-1] >> a).bit_count() % 2
    require(
        all((x >> a).bit_count() % 2 == right for x in arranged[a:]),
        "Second class split",
    )
    offset = 0
    for part in parts(n):
        if part == Parts(a, n - a, p, left, right):
            code, labels = part.save(arranged)
            return Digit(offset + code.value, size(n)), tuple(order[i] for i in labels)
        offset += part.size
    raise ValueError("No consistent two-class header")


def load(n: int, index: int) -> Graph:
    """Select a two-class header by its allocated interval."""
    for part in parts(n):
        if index < part.size:
            return part.load(index)
        index -= part.size
    raise ValueError("Invalid two-class code")
