"""Trace the actual Boolean matching network on its permutation inputs."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from .books import FALSE, FREE
from .matching import variable_count

if TYPE_CHECKING:
    from .books import Pins
    from .circuit import Circuit


class Tests(NamedTuple):
    """Three bit sets for positive rows, repeated rows and distinct absent edges."""

    rows: int = 0
    repeated: int = 0
    zeros: int = 0

    def both(self, other: Tests) -> Tests:
        """Join certificates, counting a shared subproof each time it is used."""
        return Tests(
            self.rows | other.rows,
            self.repeated | other.repeated | (self.rows & other.rows),
            self.zeros | other.zeros,
        )

    def score(self) -> tuple[int, int, int]:
        """Choose one accepting trace locally. This need not minimize root cost."""
        return self.repeated.bit_count(), self.zeros.bit_count(), self.rows.bit_count()


def graph_pins(n: int, graph: int) -> Pins:
    """Leave auxiliary flags free and forbid every edge missing from the graph."""
    return tuple(FREE if graph & (1 << i) else FALSE for i in range(n * n)) + (
        FREE,
    ) * (variable_count(n) - n * n)


def trace(c: Circuit, permutation: tuple[int, ...]) -> Tests:
    """Evaluate a DAG with a proof of the observed value of every wire.

    A false AND needs just one false input, and a false OR needs both.
    This gives the same trace as pushing negations down to the leaves.
    """
    n = len(permutation)
    if c.n != variable_count(n) or sorted(permutation) != list(range(n)):
        raise ValueError("Expected a permutation for this network")
    graph = sum(1 << (i * n + j) for i, j in enumerate(permutation))
    bits = [False, True]
    proofs = [Tests(), Tests()]
    for index in range(c.n):
        edge = index < n * n
        present = not edge or bool(graph & (1 << index))
        bits.extend((True, present))
        label = Tests()
        if edge:
            label = (
                Tests(rows=1 << (index // n)) if present else Tests(zeros=1 << index)
            )
        proofs.extend((Tests(), label))
    for op, a, b in c.gates:
        x, y = bits[a], bits[b]
        left, right = proofs[a], proofs[b]
        if op == "~":
            bits.append(not x)
            proofs.append(left)
            continue
        value = (x and y) if op == "&" else (x or y)
        bits.append(value)
        if value == (op == "&"):
            proofs.append(left.both(right))
        elif x == y:
            proofs.append(min(left, right, key=Tests.score))
        else:
            proofs.append(left if x == value else right)
    result = proofs[c.output]
    if (
        not bits[c.output]
        or result.rows != (1 << n) - 1
        or result.zeros & graph
        or not c.evaluate(graph_pins(n, graph))
    ):
        raise ArithmeticError("Network or accepting trace is inconsistent")
    return result
