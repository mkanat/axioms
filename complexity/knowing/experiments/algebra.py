"""Check two independent sides of the algebraic experiment in §9."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from typing import TYPE_CHECKING

from .circuit import Printer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .circuit import Circuit

type Equations = tuple[tuple[int, ...], ...]
DEGREE = 3


def ones(bits: int) -> Iterator[int]:
    """Yield the positions of the set bits of a nonnegative mask."""
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def mobius(n: int, bundles: tuple[int, ...]) -> dict[int, int]:
    """Form the Boolean table, interpolate, then retain the two required degrees.

    Vertex i contributes u_i. Bundle j contributes 1-y_j. A key of the result
    records which weights occur in the corresponding monomial.
    """
    size = 1 << (n + len(bundles))
    values = [
        int(all(m & bundles[j] == bundles[j] for j in ones(m >> n)))
        for m in range(size)
    ]
    for bit in range(n + len(bundles)):
        for m in range(size):
            if m & (1 << bit):
                values[m] -= values[m ^ (1 << bit)]
    out: dict[int, int] = {}
    for m in range((1 << n) - 1, size, 1 << n):
        selected = m >> n
        degree = sum(bundles[j].bit_count() for j in ones(selected))
        if degree == n and values[m]:
            out[selected] = values[m]
    return out


@dataclass(frozen=True)
class Cover:
    """Each vertex requires exactly one selected incident bundle."""

    equations: Equations
    arcs: tuple[int, ...]

    def incidence(self) -> tuple[int, ...]:
        """Transpose the constraints and verify that no bundle is empty."""
        columns = [0] * (1 + max((j for eq in self.equations for j in eq), default=-1))
        for i, eq in enumerate(self.equations):
            if len(set(eq)) != len(eq):
                raise ValueError("Repeated wire in an equation")
            for j in eq:
                columns[j] |= 1 << i
        if not all(columns):
            raise ValueError("Isolated bundle")
        return tuple(columns)

    def monomials(self) -> Iterator[int]:
        """Enumerate exact covers by branching on an uncovered vertex.

        This intentionally knows nothing about gates or cycles. Equal monomials
        are returned separately, so accidental multiplicities are detectable.
        """
        columns = self.incidence()
        rows = tuple(sum(1 << j for j in eq) for eq in self.equations)
        conflicts = []
        for mask in columns:
            conflict = 0
            for i in ones(mask):
                conflict |= rows[i]
            conflicts.append(conflict)
        touched = []
        for mask in conflicts:
            dirty = 0
            for j in ones(mask):
                dirty |= columns[j]
            touched.append(dirty)
        full = (1 << len(rows)) - 1
        stack = [(full, (1 << len(columns)) - 1, 0, full)]
        while stack:
            remaining, available, chosen, dirty = stack.pop()
            if not remaining:
                yield sum(1 << i for i, a in enumerate(self.arcs) if chosen & (1 << a))
                continue
            while dirty:
                row = dirty & -dirty
                dirty ^= row
                options = rows[row.bit_length() - 1] & available
                if options.bit_count() <= 1:
                    break
            else:
                options = rows[(remaining & -remaining).bit_length() - 1] & available
            stack.extend(
                (
                    remaining & ~columns[j],
                    available & ~conflicts[j],
                    chosen | (1 << j),
                    (dirty | touched[j]) & remaining & ~columns[j],
                )
                for j in ones(options)
            )


def split(equations: Equations, arcs: tuple[int, ...]) -> Cover:
    """Replace large fanout by a chain of equal copies with unique intermediates."""
    counts = Counter(j for eq in equations for j in eq)
    index = len(counts)
    last: dict[int, int] = {}
    out: list[tuple[int, ...]] = []
    for eq in equations:
        rewritten = []
        for j in eq:
            if j not in last:
                last[j] = j
            elif counts[j] > DEGREE:
                out.extend(((last[j], index), (index, index + 1)))
                last[j] = index + 1
                index += 2
            rewritten.append(last[j])
        out.append(tuple(rewritten))
    return Cover(tuple(out), arcs)


def reduce_circuit(circuit: Circuit) -> Cover:
    """Use the positive permission wires as ordinary input bits.

    The cycle constructor never uses negative permission wires. A complementary
    pair names every signal, so OR is the AND of the opposite signals with
    opposite output. No gate introduces a free choice once its inputs are set.
    """
    wires = [
        0,
        1,
        *range(3, circuit.base, 2),
        *range(circuit.base, circuit.base + len(circuit.gates)),
    ]
    pos = {v: 2 * i for i, v in enumerate(wires)}
    neg = {v: pos[v] + 1 for v in wires}
    equations: list[tuple[int, ...]] = [(pos[v], neg[v]) for v in wires]
    equations.extend(((neg[0],), (pos[1],), (pos[circuit.output],)))
    index = 2 * len(wires)
    for v, (op, a, b) in enumerate(circuit.gates, circuit.base):
        if op == "~":
            equations.append((pos[v], pos[a]))
            continue
        src, dst = (neg, pos) if op == "&" else (pos, neg)
        z, x, y = dst[v], src[a], src[b]
        equations.extend(
            ((z, index, x), (z, index + 1, y), (index, index + 1, index + 2))
        )
        index += 3
    return split(tuple(equations), tuple(pos[v] for v in range(3, circuit.base, 2)))


def hamiltonian(n: int) -> Circuit:
    """Check a directed permutation cycle, with one input per ordered pair."""
    if n < 1:
        raise ValueError("The cycle test needs a vertex")
    p = Printer(n * n)
    x = [[p.pin(1 + n * i + j) for j in range(n)] for i in range(n)]

    def unit(group: tuple[int, ...]) -> int:
        at_most = p.fold(
            "&", (p.invert(p.join("&", a, b)) for a, b in combinations(group, 2))
        )
        return p.join("&", p.fold("|", group), at_most)

    rows = [unit(tuple(row)) for row in x]
    cols = [unit(col) for col in zip(*x, strict=True)]
    reach = [int(i == 0) for i in range(n)]
    for _ in range(n - 1):
        reach = [
            p.join(
                "|",
                reach[j],
                p.fold("|", (p.join("&", reach[i], x[i][j]) for i in range(n))),
            )
            for j in range(n)
        ]
    return p.export(p.fold("&", rows + cols + reach))
