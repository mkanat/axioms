"""Finite constructions used to test independence examples in resolution."""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

from .books import Formula
from .check import equal, require
from .prefix_proofs import Prefix, row

if TYPE_CHECKING:
    from .prefix_proofs import Proof
    from .resolution import CNF

type Row = tuple[int, ...]
type Matrix = tuple[Row, ...]


def balance(rows: Matrix) -> tuple[tuple[bool, ...], Row]:
    """Choose one bit per row to control the sum of squared imbalances."""
    size = len(rows[0])
    scores = (0,) * size
    bits = []
    for r in rows:
        require(all(abs(v) <= 1 for v in r))
        dot = sum(a * b for a, b in zip(r, scores, strict=True))
        bits.append(dot > 0)
        sign = -1 if dot > 0 else 1
        scores = tuple(a + sign * b for a, b in zip(scores, r, strict=True))
    return tuple(bits), scores


def active(starts: Row, reveals: Matrix, length: int) -> bool:
    """Each row gives when errors of one program are discovered by length.

    Use an entry beyond the simulation limit when no error is known.
    Only evidence about a smaller active candidate size can close a window.
    """
    for i, (s, times) in enumerate(zip(starts, reveals, strict=True)):
        lo = max(i, s)
        if lo <= length and all(times[m] > length for m in range(lo, length)):
            return True
    return False


class SignedInput:
    """Require one input bit by four triples, with an optional fixed constraint.

    The switch controls the choice of which sign is enforced. The fixed
    constraint, when present, demands zero independent of the switch.
    """

    def __init__(self, value: int, *, fixed: bool) -> None:
        """Replace affected control units by copies of the same signed bit."""
        opts = (1, -1)
        data = tuple(
            (a, 2 * b, 3 * c)
            for a, b, c in product(opts, repeat=3)
            if (a > 0) == bool(value) or (fixed and a < 0)
        )
        source = Formula.padded(3, data)
        self.base = Prefix(source, 1, 1, uniform=True)
        self.n = self.base.n + 1
        self.unit = self.n if value else -self.n
        self.order = (self.n, *self.base.order)
        self.changed = {
            i: self.n if c[0] > 0 else -self.n
            for i, c in enumerate(self.base.menu, 1)
            if not fixed or c[0] > 0
        }
        rows = [
            c for c in self.base.cnf if len(c) != 1 or abs(c[0]) not in self.changed
        ]
        rows.append((self.unit,))
        for i, ctrl in self.changed.items():
            rows.extend((row((-ctrl, i)), row((ctrl, -i))))
        self.cnf: CNF = tuple(rows)

    def short(self, proof: Proof, witness: int) -> None:
        """Restore the signed control units in the prescribed elimination order."""
        for i, ctrl in self.changed.items():
            lit = i if ctrl == self.unit else -i
            equal(lit > 0, self.base.controls[i])
            proof.resolve((self.unit,), row((-self.unit, lit)), self.unit)
        self.base.short(proof, witness)
