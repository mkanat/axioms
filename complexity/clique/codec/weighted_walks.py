"""Index distinct walk tables and their completions with degree weights."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import groupby
from math import comb, factorial
from typing import TYPE_CHECKING

from . import probes
from .degree_weights import Weight
from .digits import ones, require
from .joint_degrees import System
from .matrix import Basis, bits, permute, upper
from .palette import colors, tag
from .storage import first_stop

if TYPE_CHECKING:
    from .palette import Graph


@dataclass
class Cursor:
    """Read an interval (a,b] by its choices or by a specified integer."""

    index: int | None
    start: Fraction = Fraction(0)

    def take(self, amount: Fraction, *, observed: bool) -> bool:
        """Skip an earlier sibling, or commit to a child of positive width."""
        if observed if self.index is None else self.index + 1 <= self.start + amount:
            require(amount > 0, "Empty degree interval")
            return True
        self.start += amount
        return False

    def neighborhood(self, m: int, e: int, observed: int) -> Weight:
        """Select the degree of the deleted vertex."""
        for d in range(e, m + 1, 2):
            test = Weight(m, e, d)
            amount = comb(m, d) * test.initial() / factorial(m)
            if self.take(amount, observed=d == observed):
                return test
        raise ValueError("Unknown root degree")

    def column(
        self, weight: Weight, query: System, copies: int, observed: tuple[int, ...]
    ) -> tuple[tuple[int, ...], int]:
        """Reveal counts by old class, maintaining one named representative."""
        m = weight.m
        high = 1 << (query.k - 1)
        shifts = tuple(weight.offset(x) for x in query.answers)
        prefix: list[int] = []
        for c, group in groupby(query.answers):
            size = len(tuple(group))
            end = len(prefix) + size
            other = query.answers[end:]
            for z in range(size + 1):
                table = (*prefix, *([c + high] * z), *([c] * (size - z)), *other)
                current = System(query.rows, table, query.k, (1 << m) - (1 << end))
                factor = copies * comb(size, z)
                amount = weight.mass(current, shifts, 0) * factor / factorial(m)
                if self.take(amount, observed=z == observed.count(c + high)):
                    copies = factor
                    prefix = list(table[:end])
                    break
            else:
                raise ValueError("Empty walk subtree")
        return tuple(sorted(prefix)), copies

    def refine(self, weight: Weight, k: int, seen: tuple[int, ...]) -> tuple[int, ...]:
        """Compute the distinct labels in pivot order."""
        m = weight.m
        ones_count = m - weight.d if weight.e else weight.d
        labels = (0,) * (m - ones_count) + (1,) * ones_count
        copies = comb(m, weight.d)
        for j in range(2, k + 1):
            rows = tuple(tag(c, j) for c in labels)
            test = tuple(c % (1 << j) for c in seen)
            labels, copies = self.column(weight, System(rows, labels, j), copies, test)
        require(
            copies == factorial(m) and first_stop(labels, k)[0] == k,
            "Unused label interval",
        )
        order = probes.order(tuple(tag(c, k) for c in labels), k)
        return tuple(labels[i] for i in order)


@dataclass
class Active:
    """Induced graph left after the last few nonpivots have been removed."""

    query: System
    shifts: list[int]
    known: int = 0

    def branch(self, fixed: int, end: int) -> System:
        """Ask for one row, with all pivot positions and later bits left open."""
        s = self.query
        flag = 1 << s.k
        rows = (*s.rows[:-1], s.rows[-1] + flag)
        answers = tuple(x + flag * (fixed >> i & 1) for i, x in enumerate(s.answers))
        free = (flag - 1) | ((1 << (s.n - 1)) - (1 << end))
        return System(rows, answers, s.k + 1, free)

    def remove(self, weight: Weight, basis: Basis, fixed: int) -> None:
        """Solve for the edges to pivots and fold the row into the offsets."""
        s = self.query
        target = s.answers[-1]
        for i in ones(fixed):
            target ^= s.rows[i]
        row = fixed | basis.solve(target)
        self.known += int(row.bit_count() + self.shifts.pop() < weight.d)
        answers = list(s.answers[:-1])
        for i in ones(row):
            answers[i] ^= s.rows[-1]
            self.shifts[i] += 1
        self.query = System(s.rows[:-1], tuple(answers), s.k)

    def finish(self, weight: Weight, path: Cursor, graph: Graph) -> Graph:
        """Use the weighted intervals to recover every nonpivot edge."""
        s = self.query
        basis = Basis()
        for row in s.rows[: s.k]:
            require(basis.insert(row), "Dependent pivots")
        free = [0] * (s.n - s.k)
        for v in reversed(range(s.k, s.n)):
            fixed = 0
            for i in range(s.k, v):
                test = self.branch(fixed, i + 1)
                amount = weight.mass(test, tuple(self.shifts), self.known)
                if not path.take(
                    amount, observed=bool(graph and not (graph[v] >> i & 1))
                ):
                    fixed |= 1 << i
                    free[i - s.k] |= 1 << (v - s.k)
            self.remove(weight, basis, fixed)
        return probes.complete(
            s.answers, s.rows, s.k, bits(tuple(free), upper(len(free))).value
        )


def follow(
    m: int, e: int, k: int, request: Graph | int
) -> tuple[int, Graph, tuple[int, ...]]:
    """Encode H or recover H in the identical pivot order from its index."""
    path = Cursor(request if isinstance(request, int) else None)
    graph = request if isinstance(request, tuple) else ()
    seen = colors(graph, k)
    weight = path.neighborhood(m, e, sum((c ^ e) & 1 for c in seen))
    labels = path.refine(weight, k, seen)
    positions = {x: i for i, x in enumerate(seen)}
    order = tuple(positions[x] for x in labels) if graph else ()
    rows = tuple(tag(x, k) for x in labels)
    active = Active(System(rows, labels, k), [weight.offset(c) for c in labels])
    out = active.finish(weight, path, permute(graph, order))
    require(colors(out, k) == labels, "Different table after completion")
    require(
        all(
            row.bit_count() + ((c ^ e) & 1) >= weight.d
            for row, c in zip(out, labels, strict=True)
        ),
        "The root is not minimum",
    )
    index = int(path.start)
    require(path.index in {None, index}, "Unused degree interval")
    return index, out, order
