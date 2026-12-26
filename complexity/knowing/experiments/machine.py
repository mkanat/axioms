"""An executable case of the uniform simulation, for one binary tape."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .books import Formula
from .circuit import Printer

if TYPE_CHECKING:
    from .books import Clause
    from .circuit import Circuit

type Rule = tuple[int, int, int]  # next state, written bit, movement
type Program = tuple[tuple[Rule, Rule], ...]


@dataclass(frozen=True)
class Machine:
    """Start at position and state zero. Extend the tape by zero in both directions."""

    program: Program
    accepting: int

    def run(self, n: int, word: int, steps: int) -> bool:
        """Execute the program directly, overwriting cells."""
        tape = {i: (word >> i) & 1 for i in range(n)}
        head = state = 0
        for _ in range(steps):
            state, tape[head], delta = self.program[state][tape.get(head, 0)]
            head += delta
        return state == self.accepting

    def unroll(self, n: int, steps: int) -> Circuit:
        """Leave the n input bits on positive wires. Halt states use self loops."""
        p = Printer(n)
        size = n + 2 * steps + 1
        cells = [0] * steps + [p.pin(i + 1) for i in range(n)] + [0] * (steps + 1)
        head = [int(i == steps) for i in range(size)]
        states = [int(i == 0) for i in range(len(self.program))]
        for _ in range(steps):
            read = p.fold(
                "|", (p.join("&", c, h) for c, h in zip(cells, head, strict=True))
            )
            cases = [
                (p.join("&", s, read if bit else p.invert(read)), rule)
                for s, row in zip(states, self.program, strict=True)
                for bit, rule in enumerate(row)
            ]
            states = [
                p.fold("|", (k for k, (t, _, _) in cases if t == i))
                for i in range(len(states))
            ]
            write = p.fold("|", (k for k, (_, b, _) in cases if b))
            cells = [
                p.join("|", p.join("&", h, write), p.join("&", p.invert(h), c))
                for h, c in zip(head, cells, strict=True)
            ]
            moves = {
                d: p.fold("|", (k for k, (_, _, delta) in cases if delta == d))
                for d in (-1, 0, 1)
            }
            head = [
                p.fold(
                    "|",
                    (
                        p.join("&", head[i - d], k)
                        for d, k in moves.items()
                        if 0 <= i - d < size
                    ),
                )
                for i in range(size)
            ]
        return p.export(states[self.accepting])


def as_formula(c: Circuit) -> Formula:
    """Pin the circuit output true, reserving the first n names for the input."""
    v = {wire: i for i, wire in enumerate(range(3, c.base, 2), 1)}
    v[0], v[1] = -c.n - 1, c.n + 1
    rows: list[Clause] = [(v[1],)]
    n = c.n + 1
    for wire, (op, a, b) in enumerate(c.gates, c.base):
        x, y = v[a], v[b]
        if op == "~":
            v[wire] = -x
            continue
        n += 1
        v[wire] = n
        z = n
        if op == "|":
            x, y, z = -x, -y, -z
        rows.extend([(-z, x), (-z, y), (z, -x, -y)])
    rows.append((v[c.output],))
    return Formula.padded(n, rows)


PARITY = Machine((((0, 0, 1), (1, 1, 1)), ((1, 0, 1), (0, 1, 1))), 1)
TURN = Machine(
    (((0, 1, 1), (1, 0, -1)), ((2, 0, 0), (0, 0, 1)), ((2, 0, 0), (2, 1, 0))), 2
)
