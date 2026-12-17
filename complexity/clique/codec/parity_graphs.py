"""Store an unnamed graph whose degrees all have prescribed parity."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from math import comb
from typing import TYPE_CHECKING

from . import degree_weights, distinct, weighted_walks
from .codec import validate
from .digits import Digit, bitset, require
from .matrix import bits, mirror, permute, unpack, upper
from .palette import colors
from .storage import Storage, first_stop

if TYPE_CHECKING:
    from .palette import Graph


def extend(graph: Graph, e: int) -> Graph:
    """Force degree parity e by adding one last vertex."""
    m = len(graph)
    neighbors = bitset(i for i, row in enumerate(graph) if (row.bit_count() ^ e) & 1)
    require(neighbors.bit_count() % 2 == e, "Infeasible parity")
    return (
        *(row | ((neighbors >> i & 1) << m) for i, row in enumerate(graph)),
        neighbors,
    )


def raw(n: int) -> int:
    """Count ordered graphs per feasible common parity."""
    return 1 << comb(n - 1, 2)


@dataclass(frozen=True)
class Parity:
    """Code for a prescribed parity and size, with an optional test walk length."""

    n: int
    e: int
    steps: int | None = None

    def __post_init__(self) -> None:
        """Check existence and any explicit walk length."""
        require(
            self.n > 0 and self.e in {0, 1} and not (self.n * self.e % 2),
            "Impossible degree parity",
        )
        if self.steps is not None:
            require(0 <= self.steps < self.n, "Invalid parity walk length")

    @property
    def k(self) -> int:
        """Walk length, or zero for direct coding on small instances."""
        if self.steps is not None:
            return self.steps
        m = self.n - 1
        limit = 8 * (m - 1).bit_length()
        return min(limit, m // 3)

    @cached_property
    def fallback(self) -> Storage:
        """Code for walks in the remaining graph that stop or tie."""
        m = self.n - 1
        width = (m - 1).bit_length()
        anchors = (2 * width, width + 1, width + 2)
        return min(
            (Storage(m, self.k, min(m, a)) for a in anchors), key=lambda code: code.size
        )

    @cached_property
    def omitted(self) -> int:
        """Size of the no-ties block replaced by weighted intervals."""
        m = self.n - 1
        return distinct.limit(m, self.k) << comb(m - self.k, 2)

    @cached_property
    def size(self) -> int:
        """Total assigned width, including unused indices."""
        if not self.k:
            return raw(self.n)
        return (
            self.fallback.size
            - self.omitted
            + int(degree_weights.root(self.n - 1, self.e))
        )

    def save(self, graph: Graph) -> tuple[Digit, tuple[int, ...]]:
        """Choose a minimum-degree vertex and return the index and ordering witness."""
        validate(graph)
        require(
            len(graph) == self.n and all(x.bit_count() % 2 == self.e for x in graph),
            "Unexpected degree parity",
        )
        root = min(range(self.n), key=lambda i: graph[i].bit_count())
        rest = tuple(i for i in range(self.n) if i != root)
        m = len(rest)
        child = tuple(row % (1 << m) for row in permute(graph, (*rest, root))[:m])
        if not self.k:
            return bits(child, upper(m)), (*rest, root)
        labels = colors(child, self.k)
        j, _ = first_stop(labels, self.k)
        if j == self.k and len(set(labels)) == m:
            index, _, order = weighted_walks.follow(m, self.e, self.k, child)
            value = self.fallback.size - self.omitted + index
        else:
            code, order = self.fallback.save(child)
            value = code.value - (self.omitted if j == self.k else 0)
        return Digit(value, self.size), (*(rest[i] for i in order), root)

    def load(self, value: int) -> Graph:
        """Decode the child and recover all missing edges by parity."""
        require(0 <= value < self.size, "Parity index out of bounds")
        m = self.n - 1
        if not self.k:
            return extend(tuple(mirror(unpack(value, upper(m)))), self.e)
        offset = self.fallback.size - self.omitted
        if value >= offset:
            _, child, _ = weighted_walks.follow(m, self.e, self.k, value - offset)
        else:
            early = self.fallback.size - self.fallback.sections[-1].size
            child = self.fallback.load(value + (self.omitted if value >= early else 0))
        return extend(child, self.e)
