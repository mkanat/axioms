"""Check deterministic and parity-controlled resolution families on tiny tables.

A hit is checked by a full ordinary resolution proof with both games for
each label bit. A miss is checked by satisfying the part outside the losing
games with the label fixed. No tiny loss is treated as an asymptotic bound.
"""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING

from .against_sat import solve
from .books import Formula
from .check import equal, require
from .check_random_compression import PAYLOADS, TRIPLE, WORDS, blocks, parity, switches
from .game_proofs import exclude
from .prefix_proofs import row
from .proof_code_gates import Gates, check_gates
from .resolution import encode, normalize, replay
from .resolution_games import signed

if TYPE_CHECKING:
    from .books import Clause
    from .resolution import CNF


def verdict(gates: Gates, data: CNF, absent: Clause, *, expected: bool) -> None:
    """Prove a hit by resolution or check the isolation assignment on a miss."""
    units: list[Clause] = [(y,) for y in gates.label]
    s = max(abs(i) for c in (*data, *units) for i in c)
    f = Formula.padded(s, (*data, *units))
    equal(solve(f, f.free), not expected)
    if expected:
        pi = gates.prove(data)
        for u in absent:
            known = exclude(pi, (u,), [*data, *units])
            require(known in {(), (-u,)})
            if not known:
                break
            units.append(known)
        else:
            equal(exclude(pi, (), [*data, *units]), ())
        replay(pi.cnf, encode(tuple(pi.lines)))


def direct() -> None:
    """Read a single hidden entry from every four-bit data string."""
    label = (5, 6)
    sets = tuple(combinations(range(1, 5), TRIPLE))
    choose = [
        row((-a, -b, i))
        for j, t in enumerate(sets)
        for a, b in [signed(label, j)]
        for i in t
    ]
    tests = 0
    for j in range(len(sets)):
        gates = Gates(max(label), signed(label, j))
        answers = []
        for x in PAYLOADS:
            rows = [tuple(-i for i in t) for m, t in enumerate(sets) if x >> m & 1]
            hit = bool(x >> j & 1)
            verdict(gates, normalize((*choose, *rows)), (), expected=hit)
            answers.append(hit)
            tests += 1
        equal(2 * sum(answers), len(answers))
    print(f"{tests} single-entry tests")


class Read:
    """A width-three implementation of two four-row blocks and one parity."""

    def __init__(self) -> None:
        """Fix all gates and links before filling in the data string or mask."""
        self.n = 0
        self.rows: list[Clause] = []
        self.board = blocks(TRIPLE)
        # Number the data variables consecutively starting at one.
        self.n = 1 + max(v for block in self.board for e in block for v in e)
        self.mask = tuple(self.fresh() for _ in range(4))
        self.has: dict[tuple[int, ...], int] = {}
        bits: list[int] = []
        for block in self.board:
            selected = tuple(self.fresh() for _ in block)
            for u, edge in zip(selected, block, strict=True):
                self.has[edge] = u
                self.rows.extend((-u, v + 1) for v in edge)
            # Two known absences force each of the other choices.
            self.rows.extend(combinations(selected, 3))
            bits.extend(self.rank(selected))
        # Replace the constant zero test by the first bit of the first block.
        all_off = -self.mask[0]
        for m in self.mask[1:]:
            all_off = self.both(all_off, -m)
        first = -self.both(-self.mask[0], -all_off)
        result = self.both(first, bits[0])
        for m, w in zip(self.mask[1:], bits[1:], strict=True):
            result = self.xor(result, self.both(m, w))
        self.rows.append((-result,))

    def fresh(self) -> int:
        """Reserve a variable."""
        self.n += 1
        return self.n

    def both(self, a: int, b: int) -> int:
        """Conjunction of signed literals."""
        v = self.fresh()
        self.rows.extend([(-v, a), (-v, b), (v, -a, -b)])
        return v

    def xor(self, a: int, b: int) -> int:
        """Add two bits modulo two."""
        return -self.both(-self.both(a, -b), -self.both(-a, b))

    def rank(self, selected: Clause) -> Clause:
        """Decode two bits on the four admissible words."""
        out = (self.fresh(), self.fresh())
        for w, (a, b) in enumerate(WORDS):
            self.rows.extend((-selected[a], -selected[b], i) for i in signed(out, w))
        return out

    def given(self, x: int) -> tuple[CNF, Clause]:
        """Append negative clauses for absent rows and list the failed guesses."""
        missing = sorted(self.has.keys() - switches(self.board, x))
        data = [tuple(-i - 1 for i in e) for e in missing]
        return normalize((*self.rows, *data)), tuple(self.has[e] for e in missing)


def masked() -> None:
    """Compare the full proof construction with the balanced parity predicate."""
    h = Read()
    tests = 0
    for m in PAYLOADS:
        gates = Gates(h.n, signed(h.mask, m))
        hits = 0
        for x in PAYLOADS:
            hit = parity(x, m or 1)
            verdict(gates, *h.given(x), expected=hit)
            hits += int(hit)
            tests += 1
        equal(2 * hits, len(PAYLOADS))
    print(f"{tests} parity tests")


if __name__ == "__main__":
    check_gates()
    direct()
    masked()
