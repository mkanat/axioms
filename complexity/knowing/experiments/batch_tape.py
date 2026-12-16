"""Print all existential questions of section 14 as 3-CNF or selector rows."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .books import Formula
from .saving import Build

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .batch import Labels
    from .saving import Program


def tape(p: Program) -> Formula:
    """Use one name per wire, including the two constants."""
    rows: list[tuple[int, ...]] = [(-1,), (2,), (p.output + 1,)]
    for v, (op, a, b) in enumerate(p.gates, p.n + 3):
        x, y = a + 1, b + 1
        if op == "&":
            rows.extend(((-v, x), (-v, y), (v, -x, -y)))
        elif op == "|":
            rows.extend(((v, -x), (v, -y), (-v, x, y)))
        else:
            rows.extend(((v, x), (-v, -x)))
    return Formula.padded(p.n + len(p.gates) + 2, rows)


def _checks(batch: Sequence[Formula]) -> tuple[Build, int]:
    """Give each index a selection bit and private variables for its witness."""
    m = len(batch)
    t = Build(max(1, m + sum(f.n for f in batch)))
    start = m
    checks = []
    for i, f in enumerate(batch):
        for row in f.clauses:
            clause = [t.neg(t.x[i])]
            for j in row:
                x = t.x[start + abs(j) - 1]
                clause.append(x if j > 0 else t.neg(x))
            checks.append(t.fold("|", clause))
        start += f.n
    return t, t.fold("&", checks)


def question(batch: Sequence[Formula], count: int, mask: int) -> Formula:
    """Ask for exactly count yes indices with odd intersection with the mask."""
    m = len(batch)
    if not (0 <= count <= m and 0 <= mask < 1 << m):
        raise ValueError("Count or mask out of range")
    t, ok = _checks(batch)
    bounds = t.levels(t.x[:m])
    odd = 0
    for i, x in enumerate(t.x[:m]):
        if mask >> i & 1:
            odd = t.gate("&", t.gate("|", odd, x), t.neg(t.gate("&", odd, x)))
    out = t.fold("&", [ok, bounds[count], t.neg(bounds[count + 1]), odd])
    return tape(t.finish(out))


def ask(batch: Sequence[Formula], choices: Labels) -> Formula:
    """Ask for a printed entry certified by solutions of all its selected formulas."""
    t, ok = _checks(batch)
    approved = [
        t.fold("&", (t.x[i] for i in range(len(batch)) if a >> i & 1)) for a in choices
    ]
    return tape(t.finish(t.gate("&", ok, t.fold("|", approved))))
