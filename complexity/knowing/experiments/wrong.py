"""Ask a membership comparator for help listing a unique projection.

The comparator is supplied by the caller. The tests simulate it with CaDiCaL.
No assignment or membership bit is passed back to the search algorithm.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

from .affine import greedy, label
from .batch_tape import tape
from .saving import Build

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Sequence

    from .books import Formula
    from .saving import Program

type Compare = Callable[[tuple[Formula, ...]], int]
type Reject = Callable[[tuple[int, ...]], int]
type Supply = Callable[[Projection], Iterable[int]]


def shortlist(n: int, t: int, reject: Reject) -> tuple[int, ...]:
    """Keep fewer than 4^t possible prefixes, even on unpromised inputs."""
    if n < 0 or t <= 0:
        raise ValueError("Expected nonnegative length and positive arity")
    current = (0,)
    for i in range(n):
        current += tuple(x | (1 << i) for x in current)
        while len(current) >= 1 << (2 * t):
            cols = greedy(i + 1, t, (current,))
            masks = tuple(
                sum((c >> j & 1) << h for h, c in enumerate(cols)) for j in range(t)
            )
            forbidden = reject(masks)
            new = tuple(x for x in current if label(cols, x) != forbidden)
            if len(current) == len(new):
                raise ArithmeticError("The reply should exclude at least one prefix")
            current = new
    return current


def copy_once(b: Build, p: Program, inputs: Sequence[int]) -> int:
    """Append at most one gate per source gate, preserving every shared use."""
    if len(inputs) != p.n:
        raise ValueError("Wrong number of input wires")
    wires = [0, 1, *inputs]
    for op, i, j in p.gates:
        wires.append(b.gate(op, wires[i], wires[j]))
    return wires[p.output]


def xor(b: Build, inputs: Iterable[int]) -> int:
    """Binary XOR chain using at most four gates per wire."""
    v = 0
    for x in inputs:
        v = b.fold("&", (b.gate("|", v, x), b.neg(b.gate("&", v, x))))
    return v


def _less(b: Build, x: Sequence[int], y: Sequence[int]) -> int:
    """Compare two binary strings, reading the least significant bit first."""
    v = 0
    for i, j in zip(x, y, strict=True):
        lower = b.gate("&", b.neg(i), j)
        le = b.gate("|", b.neg(i), j)
        v = b.gate("|", lower, b.gate("&", v, le))
    return v


@dataclass(frozen=True)
class Projection:
    """Ask for a sorted list of a distinct extendible j-bit prefixes."""

    program: Program
    j: int
    a: int

    def __post_init__(self) -> None:
        """Skip the empty list and the empty prefix, both known."""
        if not 1 <= self.j <= self.program.n or self.a <= 0:
            raise ValueError("Invalid projection dimensions")

    @property
    def bits(self) -> int:
        """Bits in the output alone, excluding extension witnesses."""
        return self.a * self.j

    def decode(self, x: int) -> tuple[int, ...]:
        """Drop malformed strings before any possible use as restrictions."""
        if not 0 <= x < 1 << self.bits:
            return ()
        rows = tuple((x >> (i * self.j)) % (1 << self.j) for i in range(self.a))
        if any(p >= q for p, q in pairwise(rows)):
            return ()
        return rows

    def question(self, mask: int) -> Formula:
        """Require odd parity on the projected bits specified by mask."""
        return self.label_question((mask,), 1, equal=True)

    def label_question(
        self, masks: tuple[int, ...], target: int, *, equal: bool
    ) -> Formula:
        """Ask for one accepted tuple with the specified hash or with a different one."""
        if not 0 <= target < 1 << len(masks):
            raise ValueError("Invalid target")
        if any(not 0 <= mask < 1 << self.bits for mask in masks):
            raise ValueError("Invalid parity mask")
        n = self.program.n
        b = Build(n * self.a)
        rows = [b.x[i : i + n] for i in range(0, len(b.x), n)]
        checks = [copy_once(b, self.program, x) for x in rows]
        prefixes = [x[: self.j] for x in rows]
        checks.extend(_less(b, x, y) for x, y in pairwise(prefixes))
        bits = [v for x in prefixes for v in x]
        matches = []
        for j, mask in enumerate(masks):
            h = xor(b, (v for i, v in enumerate(bits) if mask >> i & 1))
            matches.append(h if target >> j & 1 else b.neg(h))
        if equal:
            checks.extend(matches)
        else:
            checks.append(b.neg(b.fold("&", matches)))
        return tape(b.finish(b.fold("&", checks)))


def listing(t: int, compare: Compare) -> Supply:
    """Use only t simultaneous yes/no questions at a time."""

    def supply(p: Projection) -> tuple[int, ...]:
        def reject(masks: tuple[int, ...]) -> int:
            return compare(tuple(p.question(mask) for mask in masks))

        return shortlist(p.bits, t, reject)

    return supply
