"""Index completions up to the remaining permutations on at most four vertices."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, pairwise, permutations, product
from math import factorial, prod
from typing import TYPE_CHECKING

from . import symmetry
from .digits import bitset, ones, require
from .matrix import Basis, mirror, permute
from .symmetry import LIMIT, Equations

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .joint_degrees import System
    from .matrix import Edge
    from .palette import Graph
    from .symmetry import Block

type Test = tuple[tuple[Edge, ...], int]


def _edge(i: int, j: int) -> Edge:
    return (i, j) if i < j else (j, i)


@dataclass(frozen=True)
class Solutions:
    """All completions for one first-difference pattern and one internal graph."""

    basis: Basis
    rhs: int
    pivots: list[Edge]
    free: list[tuple[Edge, int]]

    @property
    def size(self) -> int:
        """Dimension converted to the number of assignments."""
        return 0 if self.basis.reduce(self.rhs)[0] else 1 << len(self.free)

    def rank(self, graph: Graph) -> int:
        """Read only the independent choices."""
        return bitset(i for i, ((v, w), _) in enumerate(self.free) if graph[v] >> w & 1)

    def load(self, n: int, code: int) -> Graph:
        """Select free edges, then solve the remaining binary system."""
        out = [0] * n
        rhs = self.rhs
        for i in ones(code):
            (v, w), column = self.free[i]
            out[v] |= 1 << w
            rhs ^= column
        for i in ones(self.basis.solve(rhs)):
            v, w = self.pivots[i]
            out[v] |= 1 << w
        return tuple(mirror(out))


def _solve(eq: Equations, tests: list[Test]) -> Solutions:
    rhs = eq.rhs
    columns = eq.coeff.copy()
    for i, (edges, bit) in enumerate(tests, eq.size):
        rhs |= bit << i
        for edge in edges:
            columns[edge] |= 1 << i
    basis = Basis()
    pivots = []
    free = []
    for edge, column in columns.items():
        if basis.insert(column):
            pivots.append(edge)
        else:
            free.append((edge, column))
    return Solutions(basis, rhs, pivots, free)


def _internal(graph: Graph, tied: Block) -> int:
    return bitset(
        i for i, (v, w) in enumerate(combinations(tied, 2)) if graph[v] >> w & 1
    )


def _least(bits: int, parts: Block) -> bool:
    pairs = list(combinations(range(len(parts)), 2))
    for order in permutations(range(len(parts))):
        if any(parts[j] != parts[v] for j, v in enumerate(order)):
            continue
        image = bitset(
            i
            for i, (v, w) in enumerate(combinations(order, 2))
            if bits >> pairs.index(_edge(v, w)) & 1
        )
        if image < bits:
            return False
    return True


class Leaf:
    """Sort rows on the singletons before canonizing the tiny internal graph."""

    def __init__(self, test: System) -> None:
        """Fix a sorted answer table."""
        self.equations = Equations(test)
        self.labels = test.answers
        self.n = test.n
        self.k = test.k
        self.groups = symmetry.classes(test)
        self.divisor = prod(factorial(len(g)) for g in self.groups)
        self.tied = tuple(v for g in self.groups for v in g)
        require(not test.free and len(self.tied) <= LIMIT, "Not a terminal table")
        self.single = tuple(i for i in range(test.n) if i not in self.tied)
        self.pairs = tuple(pair for g in self.groups for pair in pairwise(g))

    def canonical(self, graph: Graph) -> tuple[Graph, Block]:
        """Choose one representative using the external then the internal edges."""

        def key(order: Block) -> tuple[tuple[int, ...], int]:
            return tuple(
                graph[i] >> j & 1 for i in order for j in self.single
            ), _internal(graph, order)

        best = min(
            (
                p
                for p in permutations(self.tied)
                if all(
                    self.labels[i] == self.labels[v]
                    for i, v in zip(self.tied, p, strict=True)
                )
            ),
            key=key,
        )
        replace = dict(zip(self.tied, best, strict=True))
        order = tuple(replace.get(i, i) for i in range(self.n))
        return permute(graph, order), order

    def _cuts(self, graph: Graph) -> Block:
        return tuple(
            next(
                (
                    i
                    for i, v in enumerate(self.single)
                    if (graph[a] ^ graph[b]) >> v & 1
                ),
                len(self.single),
            )
            for a, b in self.pairs
        )

    def _split(self, cuts: Block) -> tuple[list[Test], Block]:
        tests: list[Test] = []
        names = list(range(self.n))
        for (a, b), index in zip(self.pairs, cuts, strict=True):
            tests.extend(((_edge(a, v), _edge(b, v)), 0) for v in self.single[:index])
            if index == len(self.single):
                names[b] = names[a]
            else:
                v = self.single[index]
                tests.extend([((_edge(a, v),), 0), ((_edge(b, v),), 1)])
        return tests, tuple(names[v] for v in self.tied)

    def cases(self) -> Iterator[tuple[Block, int, Solutions]]:
        """List polynomially many affine families, including empty ones."""
        edges = list(combinations(self.tied, 2))
        for cuts in product(range(len(self.single) + 1), repeat=len(self.pairs)):
            tests, parts = self._split(cuts)
            for bits in range(1 << len(edges)):
                if _least(bits, parts):
                    fixed: list[Test] = [
                        ((edge,), bits >> i & 1) for i, edge in enumerate(edges)
                    ]
                    yield cuts, bits, _solve(self.equations, tests + fixed)

    def save(self, graph: Graph) -> tuple[int, Block]:
        """Rank the canonical graph and return its order within the table."""
        canon, order = self.canonical(graph)
        key = self._cuts(canon), _internal(canon, self.tied)
        offset = 0
        for cuts, bits, case in self.cases():
            if key == (cuts, bits):
                value = case.rank(canon)
                require(
                    case.size > value and canon == case.load(self.n, value),
                    "Invalid orbit",
                )
                return offset + value, order
            offset += case.size
        raise ValueError("Missing orbit representative")

    def load(self, index: int) -> Graph:
        """Recover the unique representative at the specified orbit index."""
        for _, _, case in self.cases():
            if 0 <= index < case.size:
                return case.load(self.n, index)
            index -= case.size
        raise ValueError("Invalid orbit index")
