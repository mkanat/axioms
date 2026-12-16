"""Two comparison algorithms. Produce circuits for all future pins."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .books import FREE, TRUE
from .circuit import Printer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .books import Formula, Pins
    from .circuit import Circuit, Work
    from .families import Equations


def horn(f: Formula) -> tuple[Circuit, Work]:
    """Propagate definite Horn rules, tracking the complement of each forced bit."""
    p = Printer(f.n)
    bodies: list[list[tuple[int, ...]]] = [[] for _ in range(f.n + 1)]
    for clause in f.clauses:
        heads = {x for x in clause if x > 0}
        if len(heads) > 1:
            raise ValueError("Expected a Horn clause")
        bodies[next(iter(heads), 0)].append(tuple(-x for x in clause if x < 0))
    targets = range(1, f.n + 1)
    free = [0, *(p.pin(-x) for x in targets)]
    for _ in targets:
        new = free.copy()
        for i in targets:
            for body in bodies[i]:
                p.work.checks += 1
                fail = p.fold("|", (free[j] for j in body))
                new[i] = p.join("&", new[i], fail)
        free = new
    valid = [p.join("|", free[i], p.pin(i)) for i in targets]
    valid.extend(p.fold("|", (free[j] for j in body)) for body in bodies[0])
    return p.export(p.fold("&", valid)), p.work


def _packed(equations: Equations) -> Iterator[int]:
    for indices, rhs in equations:
        row = rhs
        for i in indices:
            row ^= 1 << i
        yield row


def solve_linear(equations: Equations, pins: Pins) -> int | None:
    """Use integer masks to perform GF(2) elimination for one request."""
    if any(not 1 <= x <= FREE for x in pins):
        return None
    rows = list(_packed(equations))
    rows.extend((1 << i) | int(x == TRUE) for i, x in enumerate(pins, 1) if x != FREE)
    pivots: dict[int, int] = {}
    for source in rows:
        row = source
        while row:
            v = row.bit_length() - 1
            if v == 0:
                return None
            if v not in pivots:
                pivots[v] = row
                break
            row ^= pivots[v]
    bits = 1
    for v, row in sorted(pivots.items()):
        if (row & bits).bit_count() % 2:
            bits |= 1 << v
    return bits >> 1


def _xor(p: Printer, x: int, y: int) -> int:
    both = p.join("&", x, y)
    one = p.join("|", x, y)
    return p.join("&", one, p.invert(both))


def linear(n: int, equations: Equations) -> tuple[Circuit, Work]:
    """Unroll GF(2) elimination with variable unit rows controlled by the pins."""
    p = Printer(n)
    targets = range(1, n + 1)
    valid = [p.join("|", p.pin(-i), p.pin(i)) for i in targets]
    # Coefficients 1..n precede the right hand side at position n+1.
    rows = [
        [0, *((mask >> i) & 1 for i in targets), mask & 1]
        for mask in _packed(equations)
    ]
    for i in targets:
        x, y = p.pin(-i), p.pin(i)
        row = [0] * (n + 2)
        row[i] = p.invert(p.join("&", x, y))
        row[-1] = p.invert(x)
        rows.append(row)
    basis = [[0] * (n + 2) for _ in range(n + 1)]
    for row in rows:
        for i in targets:
            chosen = row[i]
            prior = basis[i]
            install = p.join("&", chosen, p.invert(prior[i]))
            retain = p.invert(install)
            prior[i] = p.join("|", prior[i], install)
            for j in range(i + 1, n + 2):
                p.work.checks += 1
                mask = p.join("&", chosen, prior[j])
                prior[j] = p.join("|", prior[j], p.join("&", install, row[j]))
                row[j] = _xor(p, p.join("&", retain, row[j]), mask)
        valid.append(p.invert(row[-1]))
    return p.export(p.fold("&", valid)), p.work
