"""Exhaustive small graphs for a CLIQUE test with two verification circuits."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from random import Random
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Iterator

type Edge = tuple[int, int]
type Board = tuple[int, ...]
type Parts = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Layout:
    """Ordinary vertices, then two copies of the same local consistency test."""

    m: int
    rows: int
    copies: int
    states: int
    alphabet: int
    repeats: int

    @property
    def bank_size(self) -> int:
        """Count the non-guard vertices of one circuit."""
        return self.rows * self.states * self.copies

    @property
    def n(self) -> int:
        """Count all vertices outside the guard groups."""
        return self.m + 2 * self.bank_size

    @property
    def length(self) -> int:
        """Count all guard groups."""
        return self.alphabet * self.repeats

    def bank(self, x: int) -> int:
        """Use -1 for ordinary vertices."""
        return (x - self.m) // self.bank_size if x >= self.m else -1

    def state(self, x: int) -> tuple[int, int]:
        """Locate an independent row and a local assignment."""
        return divmod((x - self.m) % self.bank_size // self.copies, self.states)

    def symbol(self, x: int, j: int) -> int:
        """For small tests use evaluations of distinct lines over a prime field."""
        a, b = divmod(x, self.alphabet)
        return (a * j + b) % self.alphabet

    def free(self) -> tuple[Edge, ...]:
        """List all variable edges, including those incident to either bank."""
        return tuple((x, y) for x in range(self.m) for y in range(x + 1, self.n))

    def cross(self) -> tuple[Edge, ...]:
        """List pairs joining the two circuit copies."""
        start = self.m + self.bank_size
        return tuple(product(range(self.m, start), range(start, self.n)))

    def edges(self, table: int, fixed: int) -> Board:
        """Require the rows of one verification copy to agree on one Boolean variable."""
        g = [0] * self.n
        for x, y in combinations(range(self.m, self.n), 2):
            if self.bank(x) == self.bank(y):
                i, a = self.state(x)
                j, b = self.state(y)
                if i != j and a == b:
                    g[x] |= 1 << y
                    g[y] |= 1 << x
        for seq, bits in ((self.free(), table), (self.cross(), fixed)):
            for k, (x, y) in enumerate(seq):
                if bits >> k & 1:
                    g[x] |= 1 << y
                    g[y] |= 1 << x
        return tuple(g)

    def covered(self, g: Board, mode: int, edge: Edge) -> bool:
        """Check for common neighbors for every single state and row."""
        both = g[edge[0]] & g[edge[1]]
        base = self.m + mode * self.bank_size
        group = (1 << self.copies) - 1
        return all(
            both & (group << pos)
            for pos in range(base, base + self.bank_size, self.copies)
        )

    def good(self, g: Board) -> bool:
        """Check coverage given the small clique caps proved in separation()."""
        return all(
            self.covered(g, mode, edge)
            for edge, mode in product(self.free(), range(2))
            if self.bank(edge[1]) != mode
        )


def subcliques(g: Board, size: int) -> Iterator[Parts]:
    """Enumerate all cliques of at least the given size outside the guards."""

    def visit(pool: int, chosen: Parts) -> Iterator[Parts]:
        if len(chosen) >= size:
            yield chosen
        while pool and pool.bit_count() + len(chosen) >= size:
            bit = pool & -pool
            x = bit.bit_length() - 1
            pool ^= bit
            yield from visit(pool & g[x], (*chosen, x))

    yield from visit((1 << len(g)) - 1, ())


class Guards:
    """All edges from ordinary or circuit vertices to the guard groups."""

    def __init__(self, lay: Layout, masks: Parts, labels: tuple[Edge, ...]) -> None:
        """Precompute the complete neighborhood of each position in the guards."""
        self.lay = lay
        self.masks = masks
        self.labels = labels
        self.all = (1 << (lay.alphabet**2)) - 1
        self.groups = [
            [
                tuple(self.allowed(mode, j, x) for x in range(lay.n))
                for j in range(lay.alphabet)
            ]
            for mode in range(2)
        ]

    def allowed(self, mode: int, j: int, x: int) -> int:
        """List all compatible ordered pairs of symbols as a bitset."""
        lay = self.lay
        if lay.bank(x) != mode:
            symbol = lay.symbol(x, j)
            return sum(
                1 << (a * lay.alphabet + b)
                for a, b in product(range(lay.alphabet), repeat=2)
                if symbol in {a, b}
            )
        row, bit = lay.state(x)
        if not (self.masks[row] >> bit & 1):
            return 0
        if row:
            return self.all
        a, b = self.labels[bit]
        return 1 << (lay.symbol(a, j) * lay.alphabet + lay.symbol(b, j))

    def extends(self, chosen: Parts) -> bool:
        """Choose as many compatible guards as possible in each mode."""
        goal = self.lay.rows + 2 + self.lay.length
        for groups in self.groups:
            size = len(chosen)
            for adjacent in groups:
                common = self.all
                for x in chosen:
                    common &= adjacent[x]
                if common:
                    size += self.lay.repeats
            if size >= goal:
                return True
        return False

    def reaches(self, g: Board) -> bool:
        """Exact search without choosing a mode or imposing the two-vertex rule."""
        return any(self.extends(s) for s in subcliques(g, self.lay.rows + 2))

    def predicted(self, g: Board) -> bool:
        """Evaluate the Boolean test directly and inspect the selected edges."""
        return any(
            g[x] >> y & 1 and all(m >> i & 1 for m in self.masks)
            for i, (x, y) in enumerate(self.labels)
        )


def separation(lay: Layout) -> int:
    """Even without probability bounds, three outside vertices lose enough groups."""
    count = 0
    for vertices in combinations(range(lay.n), 3):
        missing = sum(
            len({lay.symbol(x, j) for x in vertices}) == len(vertices)
            for j in range(lay.length)
        )
        require(missing > lay.m + lay.rows - 2, vertices)
        count += 1
    return count


def exhaustive() -> tuple[int, int, int, int]:
    """Try every ordinary and cross edge, and every queried edge including copies."""
    lay = Layout(m=2, rows=1, copies=2, states=1, alphabet=5, repeats=1)
    tests = [Guards(lay, (1,), (edge,)) for edge in lay.free()]
    tests.append(Guards(lay, (0,), ((0, 1),)))
    sizes = separation(lay)
    total = passing = misses = 0
    for x, y in product(range(1 << len(lay.free())), range(1 << len(lay.cross()))):
        g = lay.edges(x, y)
        good = lay.good(g)
        passing += good
        for test in tests:
            actual = test.reaches(g)
            predicted = test.predicted(g)
            if actual != predicted:
                require(predicted and not good, x, y, test.labels)
                misses += 1
            total += 1
    require(0 < passing < total)
    require(misses > 0)
    return sizes, total, passing, misses


def sampled() -> tuple[int, int, int]:
    """Exercise inconsistent rows, both answers and both modes on bigger examples."""
    rng = Random(49004)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    lay = Layout(m=2, rows=3, copies=2, states=2, alphabet=7, repeats=2)
    sizes = separation(lay)
    witnesses = trials = 0
    free = lay.free()

    def dense(width: int) -> int:
        return sum(1 << i for i in range(width) if rng.randrange(25))

    for _ in range(240):
        table = dense(len(free))
        blank = rng.randrange(len(free))
        table &= ~(1 << blank)
        g = lay.edges(table, dense(len(lay.cross())))
        if not lay.good(g):
            continue
        labels = (free[blank], rng.choice([e for e in free if g[e[0]] >> e[1] & 1]))
        for masks in ((1, 3, 1), (1, 3, 2), (2, 3, 2), (3, 3, 3)):
            test = Guards(lay, masks, labels)
            result = test.reaches(g)
            equal(result, test.predicted(g), masks, labels)
            witnesses += result
            trials += 1
    require(0 < witnesses < trials)
    return sizes, trials, witnesses


def main() -> None:
    """Run the two finite checks and display the counts, including the control."""
    print("Triples, tests, covered graphs, uncovered false negatives", exhaustive())
    print("Triples, three-row checks and YES answers", sampled())


if __name__ == "__main__":
    main()
