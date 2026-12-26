"""Exact forward and adjoint sweeps on a sparse table of hidden bits."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from .check import equal, require

ZERO = Fraction(0)
ONE = Fraction(1)
type Cell = tuple[int, int]
type Word = tuple[int | None, ...]
type Vector = tuple[Fraction, ...]
type Location = tuple[Cell | None, ...]
Marks = frozenset[Cell]


def inner(left: Vector, right: Vector) -> Fraction:
    """Take a real inner product."""
    return sum((x * y for x, y in zip(left, right, strict=True)), ZERO)


def reflect(axis: Vector, state: Vector) -> Vector:
    """Reflect in the hyperplane perpendicular to a nonzero rational vector."""
    twice = 2 * inner(axis, state) / inner(axis, axis)
    return tuple(x - twice * y for x, y in zip(state, axis, strict=True))


def phase(loc: Location, known: Marks, state: Vector) -> Vector:
    """Apply just the observed phase flips."""
    return tuple(
        -x if j is not None and j in known else x
        for j, x in zip(loc, state, strict=True)
    )


@dataclass(frozen=True)
class Circuit:
    """One initial state, one address per coordinate and free reflections after calls."""

    start: Vector
    loc: Location
    gates: tuple[Vector, ...]
    test: Vector

    def actual(self, marks: Marks) -> Vector:
        """Evaluate the actual circuit directly, independently of the simulator."""
        v = self.start
        for gate in self.gates:
            v = reflect(gate, phase(self.loc, marks, v))
        return v

    def probability(self, v: Vector) -> Fraction:
        """Measure along the test direction."""
        return inner(self.test, v) ** 2 / inner(self.test, self.test)

    def folded(self, step: int, state: Vector) -> Vector:
        """Apply a free gate from the reflected circuit.

        Each such gate is its own transpose for these real test circuits.
        """
        n = len(self.gates)
        if step + 1 < n:
            return reflect(self.gates[step], state)
        if step + 1 == n:
            axis = self.gates[-1]
            return reflect(axis, reflect(self.test, reflect(axis, state)))
        if step + 1 < 2 * n:
            return reflect(self.gates[2 * n - 2 - step], state)
        return state


@dataclass
class Table:
    """Expose the stored row choices to the simulator through single-bit reads."""

    word: Word
    answers: dict[Cell, bool] = field(default_factory=dict)

    def read(self, cell: Cell) -> bool:
        """Record a single, previously unasked bit."""
        require(cell not in self.answers)
        i, c = cell
        self.answers[cell] = self.word[i] == c
        return self.answers[cell]


@dataclass
class Ledger:
    """Use the same cache and charge cap in both time directions."""

    columns: int
    cap: Fraction
    totals: dict[Cell, Fraction] = field(default_factory=dict)
    charges: dict[Cell, Fraction] = field(default_factory=dict)
    positive: set[Cell] = field(default_factory=set)
    increments: list[Fraction] = field(default_factory=list)

    def call(self, table: Table, loc: Location, v: Vector) -> Marks:
        """Read heavy cells, close half-read rows and charge just the unseen cells."""
        weights: dict[Cell, Fraction] = {}
        for j, x in zip(loc, v, strict=True):
            if j is not None:
                weights[j] = weights.get(j, ZERO) + x * x
        for cell, weight in weights.items():
            self.totals[cell] = self.totals.get(cell, ZERO) + weight
        heavy = {j for j, x in self.totals.items() if x > self.cap}
        seen = set(heavy)
        for row in {i for i, _ in heavy}:
            if 2 * sum(i == row for i, _ in heavy) >= self.columns:
                seen.update((row, c) for c in range(self.columns))
        for j in sorted(seen - table.answers.keys()):
            if table.read(j):
                self.positive.add(j)
        for cell, weight in weights.items():
            if cell not in seen:
                self.increments.append(weight)
                self.charges[cell] = self.charges.get(cell, ZERO) + weight
                require(self.charges[cell] <= self.cap)
        equal(set(table.answers), seen)
        require(len(seen) <= 2 * len(heavy))
        return frozenset(self.positive)

    def hidden(self, marks: Marks) -> Fraction:
        """Retain the charge on a mark discovered later."""
        return sum((self.charges.get(j, ZERO) for j in marks), ZERO)


@dataclass(frozen=True)
class Answer:
    """Keep both values so tests can see what the repair changes."""

    raw: Fraction
    corrected: Fraction
    before_reverse: Marks


def simulate(circuit: Circuit, table: Table, book: Ledger) -> Answer:
    """Estimate a probability without accessing hidden row choices."""
    v = circuit.start
    history: list[tuple[Vector, Marks]] = []
    for t in range(2 * len(circuit.gates)):
        known = book.call(table, circuit.loc, v)
        history.append((v, known))
        v = circuit.folded(t, phase(circuit.loc, known, v))
    raw = (1 - inner(circuit.start, v)) / 2
    before = frozenset(book.positive)
    w = circuit.start
    backward: list[Vector] = []
    for t in reversed(range(len(history))):
        w = circuit.folded(t, w)
        backward.append(w)
        seen = book.call(table, circuit.loc, w)
        w = phase(circuit.loc, seen, w)
    final = frozenset(book.positive)
    repair = ZERO
    for (state, known), zeta in zip(history, reversed(backward), strict=True):
        repair += inner(zeta, phase(circuit.loc, final, state)) - inner(
            zeta, phase(circuit.loc, known, state)
        )
    return Answer(raw, raw - repair / 2, before)


def state_estimate(circuit: Circuit, table: Table, book: Ledger) -> Vector:
    """Estimate the state in one forward pass with a fresh ledger."""
    v = circuit.start
    for axis in circuit.gates:
        known = book.call(table, circuit.loc, v)
        v = reflect(axis, phase(circuit.loc, known, v))
    return v
