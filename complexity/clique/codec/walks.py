"""Packing arbitrary bits into an unnamed graph via distinct walk labels.

The width calculation uses units of 2**n per labeled table. At a leaf we
have n! tables for each sorted label set. The program visits only nonempty
classes and never builds an array indexed by all 2**k colors.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from math import comb, factorial
from typing import TYPE_CHECKING

from .codec import validate
from .digits import ones, require
from .matrix import Basis, bits, independent, mirror, permute, residual, unpack, upper
from .palette import colors, full

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .palette import Graph

type Classes = dict[int, int]
PAIR = 2


def _reserve(n: int, k: int, j: int) -> int:
    """Allocate the union bound for failures at levels strictly after j."""
    return (comb(n, 2) + 1) * ((4**k - 4 ** (j + 1)) // 3) if j < k else 0


def budget(n: int, k: int) -> int:
    """Lower bound in scaled units before assigning names to the labels."""
    require(1 <= k < n, "Walk length outside the vertex range")
    left = (1 << n) - (comb(n, 2) << (n - k)) - _reserve(n, k, 0)
    return max(0, left) * full(n, k)


def count(n: int, k: int) -> int:
    """Count the allotted messages, including the free nonpivot edges."""
    unit = factorial(n) << n
    leaves = -(-budget(n, k) // unit)
    return leaves << comb(n - k, 2)


@dataclass
class Future:
    """Linear equations and tied pairs in the as-yet unsplit classes."""

    basis: Basis = field(default_factory=Basis)
    size: int = 0
    pairs: int = 0
    forced: int = 0

    def add(self, row: int, size: int) -> None:
        """Update the coordinates of forced parities for two-element classes."""
        self.size += size
        self.pairs += comb(size, 2)
        remainder, coeff = self.basis.reduce(row)
        if remainder:
            if size == PAIR:
                self.forced |= 1 << len(self.basis.pivots)
            self.basis.insert(row)
        else:
            self.forced &= ~coeff

    def measure(self, target: int) -> tuple[int, int]:
        """Count assignments and twice the mean number of remaining ties."""
        bad, parity = self.basis.reduce(target)
        if bad:
            return 0, 0
        size = 1 << (self.size - len(self.basis.pivots))
        ties = (
            self.pairs
            + self.forced.bit_count()
            - 2 * (parity & self.forced).bit_count()
        )
        return size, ties


def _suffix(classes: Classes, rows: Classes | None = None) -> list[Future]:
    out = [Future()]
    for color, size in reversed(classes.items()):
        old = out[-1]
        tail = Future(Basis(), old.size, old.pairs, old.forced)
        tail.basis.pivots = old.basis.pivots.copy()
        tail.add(2 * color + 1 if rows is None else rows[color], size)
        out.append(tail)
    out.pop()
    return out


class Prefix:
    """Quotient by the span of old columns on the already fixed vertices."""

    def __init__(self, n: int, j: int) -> None:
        """Keep one binary syndrome per prescribed position."""
        self.n = n
        self.j = j
        self.basis = Basis()
        self.reps: list[int] = []
        self.columns: list[int] = []
        self.frequencies: Counter[int] = Counter()

    def extend(self, row: int, size: int) -> None:
        """For each dependent row add one independent parity check."""
        for _ in range(size):
            i = len(self.columns)
            if self.basis.insert(row):
                self.reps.append(i)
                self.columns.append(0)
            else:
                check = 1 << i
                for s in ones(self.basis.solve(row)):
                    self.columns[self.reps[s]] |= check
                self.columns.append(check)
        self.frequencies = Counter(self.columns)

    def bad(self, assigned: int) -> int:
        """Count predictions with zero or two flipped bits that agree so far."""
        syndrome = 0
        for i in ones(assigned):
            syndrome ^= self.columns[i]
        left = self.n - len(self.columns)
        pairs = sum(
            count * self.frequencies[s ^ syndrome]
            for s, count in self.frequencies.items()
        )
        if syndrome == 0:
            pairs -= len(self.columns)
        ways = pairs // 2 + left * self.frequencies[syndrome]
        if syndrome == 0:
            ways += comb(left, 2) + 1
        return ways << (self.j - len(self.reps))


def _target(classes: Classes, level: int) -> int:
    if level == 1:
        return 0
    high = 1 << (level - 2)
    value = 0
    for color, m in classes.items():
        if color & high and m % 2:
            value ^= color & (high - 1)
    return value


@dataclass
class Branch:
    """A choice of how many vertices of the current class acquire bit one."""

    size: int
    rhs: int
    fixed: int
    ties: int
    mult: int
    width: int


class Level:
    """Split one sparse histogram in numeric color order."""

    def __init__(self, n: int, k: int, j: int, classes: Classes) -> None:
        """Begin one column with the alternation equations still outstanding."""
        self.n = n
        self.j = j
        self.complete = j == k
        self.remaining = (1 << n) - _reserve(n, k, j)
        self.pair_unit = 1 << (n - (k - j) - 1)
        self.factor = full(n, k) // full(n, j)
        self.rows: Classes | None = None
        self.equations = _suffix(classes)
        self.checks = Prefix(n, j)
        self.state = Branch(0, _target(classes, j), 0, 0, 1, 0)
        self.used = 0

    def choices(self, color: int, m: int) -> Iterator[Branch]:
        """Compute lower bounds for all children before descending."""
        row = 2 * color + 1 if self.rows is None else self.rows[color]
        later = self.equations.pop()
        old = self.state
        start = self.used
        self.used += m
        if not self.complete:
            self.checks.extend(row, m)
        for z in range(m + 1):
            rhs = old.rhs ^ (row if z % 2 else 0)
            fixed = old.fixed | (((1 << z) - 1) << start)
            ties = old.ties + comb(z, 2) + comb(m - z, 2)
            ways, twice = later.measure(rhs)
            scaled = ways * (self.remaining - (2 * ties + twice) * self.pair_unit)
            if not self.complete and scaled > 0:
                scaled -= self.checks.bad(fixed) << self.n
            mult = old.mult * comb(m, z)
            yield Branch(z, rhs, fixed, ties, mult, max(0, scaled) * mult * self.factor)


@dataclass
class Path:
    """Follow either an integer into the tree or a received leaf back to its rank."""

    n: int
    k: int
    index: int | None
    offset: int = 0
    copies: int = 1

    def select(self, steps: Iterator[Branch], target: int) -> Branch:
        """Skip the same positive subintervals in either direction."""
        for step in steps:
            width = self.copies * step.width
            inside = (
                step.size == target
                if self.index is None
                else self.index < self.offset + width
            )
            if inside:
                require(width > 0, "Walk label set has no allocated interval")
                return step
            self.offset += width
        raise ValueError("No available child in the walk interval")

    def refine(
        self, classes: Classes, level: Level, received: tuple[int, ...]
    ) -> Classes:
        """Choose the split counts for every class of the current column."""
        j = level.j
        flag = 1 << (j - 1)
        observed = Counter(c % (2 * flag) for c in received)
        low: Classes = {}
        high: Classes = {}
        for c, m in classes.items():
            steps = level.choices(c, m)
            level.state = self.select(steps, observed[c + flag])
            z = level.state.size
            if z < m:
                low[c] = m - z
            if z:
                high[c + flag] = z
        self.copies *= level.state.mult
        return low | high

    def follow(self, received: tuple[int, ...] = ()) -> tuple[int, ...]:
        """Return the increasingly ordered distinct labels."""
        classes = {0: self.n}
        for j in range(1, self.k + 1):
            level = Level(self.n, self.k, j, classes)
            classes = self.refine(classes, level, received)
        require(
            len(classes) == self.n and self.copies == factorial(self.n), "Tied labels"
        )
        return tuple(classes)


def _order(labels: tuple[int, ...], k: int) -> tuple[tuple[int, ...], Basis]:
    reps, basis = independent(range(len(labels)), labels, k)
    chosen = set(reps)
    return (*reps, *(i for i in range(len(labels)) if i not in chosen)), basis


def fill(labels: tuple[int, ...], k: int, value: int) -> Graph:
    """Specify the nonpivot pairs and complete every other bit by the walk equations."""
    order, basis = _order(labels, k)
    arranged = tuple(labels[i] for i in order)
    n = len(labels)
    free = mirror(unpack(value, upper(n - k)))
    rows = [0] * k + [row << k for row in free]
    for i in range(k, n):
        coeff = basis.solve(residual(rows, arranged, k, i))
        rows[i] |= coeff
        for z in ones(coeff):
            rows[z] |= 1 << i
    for i in range(k):
        rows[i] |= basis.solve(residual(rows, arranged, k, i))
    graph = tuple(rows)
    validate(graph)
    require(colors(graph, k) == arranged, "Inconsistent completion")
    return graph


def send(n: int, k: int, message: int) -> Graph:
    """Send an integer below count(n,k) in an unnamed n-vertex graph."""
    require(0 <= message < count(n, k), "Message outside the walk code")
    table, free = divmod(message, 1 << comb(n - k, 2))
    rank = table * (factorial(n) << n)
    return fill(Path(n, k, rank).follow(), k, free)


def receive(graph: Graph, k: int) -> int:
    """Recover the original integer in any vertex order."""
    validate(graph)
    n = len(graph)
    total = count(n, k)
    labels = colors(graph, k)
    ordered = tuple(sorted(labels))
    path = Path(n, k, None)
    require(path.follow(ordered) == ordered, "Wrong label partition")
    positions = {label: i for i, label in enumerate(labels)}
    order, _ = _order(ordered, k)
    arranged = permute(graph, tuple(positions[ordered[i]] for i in order))
    free = bits(tuple(row >> k for row in arranged[k:]), upper(n - k))
    unit = factorial(n) << n
    table = -(-path.offset // unit)
    value = table * free.size + free.value
    require(value < total, "Unused walk interval")
    return value
