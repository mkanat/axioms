"""Gated reachability games for single-answer proof compression.

The label can be read from winning proofs. A formula with the correct label
fixed splits into one disabled and one losing component per label bit.
"""

from __future__ import annotations

from functools import cache
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from .against_sat import solve
from .books import Formula
from .check import equal, require
from .prefix_proofs import Proof, row
from .resolution import encode, normalize, replay
from .resolution_games import Arena, Game

if TYPE_CHECKING:
    from .books import Clause
    from .resolution import CNF


class Pair(NamedTuple):
    """Use the same underlying game at two different starts."""

    won: Arena
    lost: Arena


@cache
def examples() -> Pair:
    """Start 2 reaches the target in one round and start 0 can avoid it."""
    g = Game(((1, 1, 0, 2), (1, 1, 0, 1), (3, 3, 0, 0), (3, 3, 3, 3)), frozenset({3}))
    win = Arena(g, 2, 2, 1, 1)
    lose = Arena(g, 0, 2, 1, 1)
    equal(g.attractor().keys(), {2, 3})
    return Pair(win, lose)


def move(c: Clause, offset: int) -> Clause:
    """Translate variable numbers while keeping signs."""
    return tuple(x + offset if x > 0 else x - offset for x in c)


def attach(a: Arena, out: int, offset: int) -> CNF:
    """Replace only the root power unit by a disjunction."""
    require(0 < abs(out) <= offset)
    root = (a.rows[0].power,)
    require(root in a.cnf)
    return tuple(
        row((out, *move(c, offset))) if c == root else move(c, offset) for c in a.cnf
    )


def residual(rows: CNF, true: set[int]) -> CNF:
    """Keep every clause that survives a partial assignment."""
    require(true.isdisjoint(-x for x in true))
    return normalize(
        tuple(x for x in c if -x not in true) for c in rows if true.isdisjoint(c)
    )


def active_proof(a: Arena, out: int, offset: int, pi: Proof) -> None:
    """Replay an ungated refutation in the guarded formula, deriving a unit."""
    active = Proof(a.cnf)
    a.short(active, a.start)
    translated: list[Clause] = [()]
    for line in active.lines:
        if line.right:
            c = pi.resolve(
                translated[line.left], translated[line.right], line.pivot + offset
            )
        else:
            c = move(line.row, offset)
            if line.row == (a.rows[0].power,):
                c = row((out, *c))
            pi.get(c)
        translated.append(c)
    equal(translated[-1], (out,))


def check_gates() -> None:
    """Compare all four residual games, and prove both polarities of a unit."""
    wins, losses = examples()
    for a, out in product((wins, losses), (-1, 1)):
        gated = attach(a, out, 1)
        equal(residual(gated, {-out}), normalize(move(c, 1) for c in a.cnf))
        for unit in (out, -out):
            f = Formula.padded(a.n + 1, (*gated, (unit,)))
            equal(solve(f, f.free), unit == out)
        if a is wins:
            pi = Proof(gated)
            active_proof(a, out, 1, pi)
            replay(pi.cnf, encode(tuple(pi.lines)), prefix=True)
    print("Four guarded starts, eight SAT checks and two derived units")


class Gates:
    """Turn a given label into a paired game for each of its bits."""

    def __init__(self, start: int, label: Clause) -> None:
        """Allocate disjoint copies above all small address variables."""
        self.label = label
        self.wins: list[tuple[int, int]] = []
        self.rows: list[Clause] = []
        winning, losing = examples()
        for y in label:
            for sign in (-abs(y), abs(y)):
                arena = winning if sign == y else losing
                gate = attach(arena, sign, start)
                self.rows.extend(gate)
                if sign == y:
                    self.wins.append((sign, start))
                    disabled = residual(gate, {y})
                    expected = (
                        move(c, start)
                        for c in winning.cnf
                        if c != (winning.rows[0].power,)
                    )
                    equal(disabled, normalize(expected))
                else:
                    equal(
                        residual(gate, {y}),
                        normalize(move(c, start) for c in losing.cnf),
                    )
                start += arena.n
        self.n = start

    def prove(self, rows: CNF) -> Proof:
        """Derive the true units before using any data clauses."""
        pi = Proof((*self.rows, *rows))
        for y, start in self.wins:
            active_proof(examples().won, y, start, pi)
        return pi
