"""Verify the finite claims underlying the two resolution constructions."""

from __future__ import annotations

from itertools import product

from .check import equal, require
from .check_resolution_games import no_model
from .proof_intervals import SignedInput, active, balance
from .regular_proofs import Regular
from .resolution import encode, replay
from .resolution_games import Arena, Game

BITS = (0, 1)
WIDTH = 3


def predictions() -> None:
    """Enumerate all pairs of prediction algorithms on three pairs of inputs."""
    truth = tuple(product(BITS, repeat=2 * WIDTH))
    count = 0
    for a, b in product(truth, repeat=2):
        rows = tuple(
            tuple(f[2 * i + 1] - f[2 * i] for f in (a, b)) for i in range(WIDTH)
        )
        signs, scores = balance(rows)
        right = tuple(
            sum(f[2 * i + z] == (z ^ d) for i, d in enumerate(signs) for z in BITS)
            for f in (a, b)
        )
        equal(tuple(x - WIDTH for x in right), scores)
        require(sum(s * s for s in scores) <= WIDTH * len(scores))
        count += 1
    print(f"{count} pairs of predictors")


def intervals() -> None:
    """Check that an arbitrary delay still includes the first error after opening."""
    slots = tuple(range(WIDTH + 1))
    tests = 0
    for flat in product(slots, repeat=2 * WIDTH):
        evidence = (flat[:WIDTH], flat[WIDTH:])
        for starts in product(slots, repeat=2):
            selected = [active(starts, evidence, n) for n in range(WIDTH)]
            expected = [False] * WIDTH
            for j, s in enumerate(starts):
                lo = max(j, s)
                close = min(
                    (max(m + 1, evidence[j][m]) for m in range(lo, WIDTH)),
                    default=WIDTH,
                )
                for n in range(lo, close):
                    expected[n] = True
                bad = [n for n in range(lo, WIDTH) if evidence[j][n] < WIDTH]
                if bad:
                    require(selected[bad[0]])
            equal(selected, expected)
            tests += 1
    print(f"{tests} schedules, including immediate and delayed errors")


def compare(a: Regular, b: Regular) -> None:
    """Require identical slots and exactly one plus/minus exchange."""
    equal(a.order, b.order)
    left, right = (sorted(obj.cnf, key=lambda c: tuple(map(abs, c))) for obj in (a, b))
    changes = []
    for c, d in zip(left, right, strict=True):
        for u, v in zip(c, d, strict=True):
            equal(abs(u), abs(v))
            if u != v:
                changes.append(u)
    equal(len(changes), len(BITS))
    equal(sum(changes), 0)


def estimates() -> None:
    """Position bits encode the branch, the data row and the output polarity."""
    rows = ((1, 1, 1), (1, 0, 1))
    table, _ = balance(rows)
    equal(sum(table), 1)
    moves = tuple((i, i, i, i) for i in range(8))
    targets = frozenset(
        4 * j + 2 * x + z for j, x, z in product(BITS, repeat=3) if z ^ (j and table[x])
    )
    game = Game(moves, targets)
    equal(frozenset(game.attractor()), targets)
    won = 0
    for x, z in product(BITS, repeat=2):
        pair = []
        for j in BITS:
            start = 4 * j + 2 * x + z
            arena = Arena(game, start, 2, 1, 1)
            h = Regular(arena, frozenset(arena.rows[0].x))
            pair.append(h)
            no_model(h)
            if start in targets:
                proof = h.short(start)
                replay(h.cnf, encode(tuple(proof.lines)))
                won += 1
        compare(*pair)
    equal(2 * won, len(moves))
    print(f"Four game pairs, {won} checked winning proofs")


def search() -> None:
    """Check both copies of a switch in the ordered proof construction."""
    count = 0
    for fixed in (False, True):
        pair = []
        for value in BITS:
            source = SignedInput(value, fixed=fixed)
            h = Regular(source, frozenset({source.n}))
            no_model(h)
            pair.append(h)
            sols = source.base.source.solutions()
            equal(bool(sols), not fixed or not value)
            for witness in sols:
                equal(witness & 1, value)
                h.short(witness).verify(h.order)
                count += 1
        compare(*pair)
    print(f"Two proof search pairs, {count} checked ordered proofs")


if __name__ == "__main__":
    predictions()
    intervals()
    estimates()
    search()
