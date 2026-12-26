"""Enumerate opposite corners and exact clique supports for Negations for CLIQUE."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from math import isqrt, prod
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Iterator

type Edge = tuple[int, int]
type Tile = tuple[Edge, ...]
type Bit = tuple[int, int, int, int]  # chunks, tile, color
type Support = frozenset[Bit]


def tone(x: int, t: int) -> int:
    """XOR the t letters of a point packed into t² bits."""
    result = 0
    for i in range(t):
        result ^= (x >> (t * i)) % (1 << t)
    return result


def tiles(t: int) -> Iterator[Tile]:
    """Generate all ordered bases and all origins of color zero."""
    w = 1 << t
    roots = [x for x in range(w**t) if not tone(x, t)]
    for basis in product(range(1, w), repeat=t):
        masks = [0]
        for j, d in enumerate(basis):
            masks += [x ^ (d << (j * t)) for x in masks]
        row = {tone(x, t): x for x in masks}
        if len(row) == w:
            for origin in roots:
                yield tuple(
                    (origin ^ row[i], origin ^ row[i] ^ masks[-1]) for i in range(w)
                )


def geometry(t: int) -> None:
    """Check disjointness and inducedness in the union of all the tiles."""
    w = 1 << t
    points = w**t
    all_tiles = list(tiles(t))
    equal(len(all_tiles), points // w * prod(w - (1 << i) for i in range(t)))
    edges: set[Edge] = set()
    for tile in all_tiles:
        equal(len(tile), w)
        shift = tone(tile[0][1], t)
        for s, (x, y) in enumerate(tile):
            equal(tone(x, t), s)
            equal(tone(y, t), s ^ shift)
            require((x, y) not in edges)
            edges.add((x, y))
    for tile in all_tiles:
        for i, (x, _) in enumerate(tile):
            for j, (_, y) in enumerate(tile):
                equal((x, y) in edges, i == j)
    require(4 * len(edges) >= points**2)
    print(
        f"t={t}, points={points}, tiles={len(all_tiles)}, edges={len(edges)}/{points**2}"
    )


@dataclass(frozen=True)
class Guard:
    """A proposed symbol and matching for a row."""

    row: int
    p: int
    letter: int


@dataclass(frozen=True)
class Corner:
    """An endpoint in one of the two arrays of chunks."""

    right: bool
    chunk: int
    point: int
    row: int


@dataclass(frozen=True)
class Check:
    """A polynomial evaluation block with its boundary sums."""

    block: int
    batch: int
    word: int
    before: int
    after: int


@dataclass(frozen=True)
class Dummy:
    """A universal vertex used to increase the desired clique size."""

    role: int


type Vertex = Guard | Corner | Check | Dummy


@dataclass
class Graph:
    """The positive projection for small, binary examples."""

    t: int
    chunks: int
    active: int
    degree_bound: int
    batch_size: int
    selected: list[Tile]
    padding: int

    @property
    def rows(self) -> int:
        """Count the padded rows."""
        return 1 << (self.t - 1)

    @property
    def blocks(self) -> int:
        """Count blocks of coefficients."""
        return (self.degree_bound + self.batch_size - 1) // self.batch_size

    def grid(self, block: int, j: int) -> list[Vertex]:
        """Choose the word and incoming sums, then compute the outgoing sums."""
        b = self.batch_size
        labels: list[Vertex] = []
        for word, before in product(range(1 << b), repeat=2):
            after = before
            for i in range(b):
                point = (j * b + i) % 2
                for h in range(b):
                    power = block * b + h
                    if power < self.degree_bound:
                        after ^= ((word >> h) & 1) * point**power << i
            labels.append(Check(block, j, word, before, after))
        return labels

    def parts(self) -> list[list[Vertex]]:
        """Two-letter alphabet. A row's slot is twice the row plus the letter."""
        out: list[list[Vertex]] = [
            [Guard(i, p, a) for p in range(len(self.selected)) for a in range(2)]
            for i in range(self.rows)
        ]
        for right in (False, True):
            side: list[list[Vertex]] = [[] for _ in range(self.rows)]
            for u in range(self.chunks):
                for x in range(1 << (self.t * self.t)):
                    row = tone(x, self.t) // 2
                    side[row].append(Corner(right, u, x, row))
            out.extend(side)
        b = self.batch_size
        for block in range(self.blocks):
            out.extend(self.grid(block, j) for j in range((self.rows + b - 1) // b))
        out.extend([[Dummy(i)] for i in range(self.padding)])
        return out

    def guarding(self, v: Guard, w: Vertex) -> bool:
        """Enforce agreement on the matching, endpoints and boundary values."""
        if isinstance(w, Guard):
            return v.p == w.p
        if isinstance(w, Corner):
            x, y = self.selected[v.p][2 * v.row + v.letter]
            desired = y if w.right else x
            return tone(desired, self.t) // 2 != w.row or desired == w.point
        if isinstance(w, Check):
            j, i = divmod(v.row, self.batch_size)
            if j == w.batch:
                if not w.block and (w.before >> i) & 1:
                    return False
                if w.block + 1 == self.blocks and ((w.after >> i) & 1) != v.letter:
                    return False
        return True

    def fixed(self, v: Vertex, w: Vertex) -> bool:
        """Constant part of the edge predicate. Roles are ordered as in parts()."""
        if isinstance(v, Guard):
            return self.guarding(v, w)
        if isinstance(v, Corner) and isinstance(w, Corner) and v.right == w.right:
            return v.chunk == w.chunk
        if isinstance(v, Check) and isinstance(w, Check):
            if v.block == w.block:
                return v.word == w.word
            if v.batch == w.batch and v.block + 1 == w.block:
                return v.after == w.before
        return True

    def cliques(self) -> set[Support]:
        """Enumerate cliques in the all-ones graph, retaining their variable edges."""
        edge = {
            (x, y): (p, i)
            for p, tile in enumerate(self.selected)
            for i, (x, y) in enumerate(tile)
            if i // 2 < self.active
        }
        layers = self.parts()
        # Construct adjacency masks before doing the search. Edges within a
        # layer are absent, so a full clique has exactly one vertex per layer.
        neighbors: dict[Vertex, list[int]] = {}
        variable: dict[tuple[Vertex, Vertex], Bit] = {}

        def adjacent(v: Vertex, later: list[Vertex]) -> int:
            mask = 0
            for idx, w in enumerate(later):
                if not self.fixed(v, w):
                    continue
                mask |= 1 << idx
                if (
                    isinstance(v, Corner)
                    and isinstance(w, Corner)
                    and v.right != w.right
                ):
                    address = edge.get((v.point, w.point))
                    if address is not None:
                        variable[(v, w)] = (v.chunk, w.chunk, *address)
            return mask

        for j, part in enumerate(layers):
            for v in part:
                neighbors[v] = [adjacent(v, later) for later in layers[j + 1 :]]
        equal(len(variable), self.chunks**2 * len(self.selected) * self.active * 2)
        equal(len(set(variable.values())), len(variable))
        found: set[Support] = set()

        def visit(chosen: list[Vertex], possible: list[int]) -> None:
            if not possible:
                found.add(
                    frozenset(
                        variable[(v, w)]
                        for j, v in enumerate(chosen)
                        for w in chosen[j + 1 :]
                        if (v, w) in variable
                    )
                )
                return
            options = possible[0]
            while options:
                flag = options & -options
                options ^= flag
                v = layers[len(chosen)][flag.bit_length() - 1]
                rest = [a & b for a, b in zip(possible[1:], neighbors[v], strict=True)]
                if all(rest):
                    visit([*chosen, v], rest)

        visit([], [(1 << len(layer)) - 1 for layer in layers])
        print(
            f"vertices={len(neighbors)}, k={len(layers)}, bits={len(variable)}, supports={len(found)}"
        )
        return found

    def direct(self) -> set[Support]:
        """Evaluate binary polynomials by Horner's rule without using the grid."""
        expected: set[Support] = set()
        for coeff in product((0, 1), repeat=self.degree_bound):
            slots: list[int] = []
            for i in range(self.active):
                y = 0
                for c in reversed(coeff):
                    y = ((i * y) ^ c) % 2
                slots.append(2 * i + y)
            for u, v in product(range(self.chunks), repeat=2):
                expected.update(
                    frozenset((u, v, p, s) for s in slots)
                    for p in range(len(self.selected))
                )
        return expected


def sizes(ell: int) -> None:
    """Check both sides of the floor in the chunk count."""
    m = ell.bit_length() - 1 + 14
    v = 3 + (24 * ell * (m + m.bit_length() - 1) - 1).bit_length()
    q = 1 << v
    b = isqrt(ell) + 1
    columns = 2 * ell * v
    roles = 3 * q + 2 * b * (q // b + 1)
    p = 1 << (4 * v * v)
    overhead = q * q * p * p + 2 * b * (q // b + 1) * q ** (2 * b)
    require(columns < q and roles <= 7 * q)
    require(q <= 8192 * ell * (ell.bit_length() + 1))
    u = 1 << (8 * v * v + 2 * b * v + 3 * v + 4)
    for slack in (u, u + 4 * p - 1, u + 4 * p):
        a = slack // (4 * p)
        require(2 * a * p + overhead <= slack)
        require(slack <= 8 * a * p)


def main() -> None:
    """Check the geometry, four exact projections and the finite budgets."""
    for t in range(4):
        geometry(t)
    pair = list(tiles(2))
    sample = list(tiles(3))[::1311]
    for graph in (
        Graph(2, 2, 2, 1, 1, pair, 3),
        Graph(2, 2, 2, 2, 1, pair, 0),
        Graph(2, 2, 1, 1, 1, pair, 1),
        Graph(3, 1, 3, 3, 2, sample, 2),
    ):
        equal(graph.cliques(), graph.direct())
    for ell in range(10, 1001):
        sizes(ell)
    print("991 parameter choices, three slack values each")


if __name__ == "__main__":
    main()
