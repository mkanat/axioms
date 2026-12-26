"""Reproduce the finite game, clause and proof checks for resolution width."""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

from .against_sat import solve
from .books import Formula
from .check import equal, require
from .prefix_proofs import Proof, chain
from .regular_proofs import Regular
from .resolution import encode, replay
from .resolution_games import BINARY, Arena, Game, signed

if TYPE_CHECKING:
    from .resolution_games import Station


def safe(g: Game) -> set[int]:
    """Enumerate every closed target-free region, independently of the attractor."""
    out: set[int] = set()
    for mask in range(1 << len(g.moves)):
        region = {x for x in range(len(g.moves)) if (mask >> x) & 1}
        if region & g.targets:
            continue
        if all(
            any(g.step(x, b, c) in region for c in BINARY)
            for x in region
            for b in BINARY
        ):
            out.update(region)
    return out


def disabled(u: Station) -> None:
    """Either common bit satisfies every owned clause without consulting children."""
    for value in (True, False):
        true = {-u.power}
        true.update(x if value != flip else -x for x, flip in u.off.items())
        require(all(not true.isdisjoint(c) for c in u.clauses()))


def tiny() -> None:
    """Exhaust all one-bit games and replay a real refutation for every winning start."""
    games = won = lost = 0
    choices = tuple(product(BINARY, BINARY, BINARY, BINARY))
    for moves in product(choices, choices):
        for targets in ((), (0,), (1,), (0, 1)):
            g = Game(moves, frozenset(targets))
            games += 1
            safe_region = safe(g)
            equal(set(g.attractor()), set(BINARY) - safe_region)
            for x in BINARY:
                arena = Arena(g, x, 2, 1, 1)
                if x in safe_region:
                    lost += 1
                    continue
                pi = Proof(arena.cnf)
                arena.short(pi, x)
                checked = replay(arena.cnf, encode(tuple(pi.lines)))
                require(checked.width <= 2 * len(arena.rows[0].conditions(x)) + 2)
                won += 1
    print("Two-state games, checked refutations, losing starts", games, won, lost)


def no_model(arena: Arena | Regular) -> None:
    """Check unconditional unsatisfiability independently by CaDiCaL."""
    f = Formula.padded(arena.n, arena.cnf)
    require(not solve(f, f.free))


def switches() -> None:
    """Move one root bit and compare every occurrence before and after splitting."""
    g = Game(((1, 1, 0, 2), (1, 1, 0, 1), (3, 3, 0, 0), (3, 3, 3, 3)), frozenset({3}))
    equal(safe(g), {0, 1})
    anchor = Arena(g, 0, 2, 1, 2)
    base = Regular(anchor, frozenset(anchor.rows[0].x))
    shape = sorted(base.cnf, key=lambda c: tuple(map(abs, c)))
    for x in range(len(g.moves)):
        arena = Arena(g, x, 2, 1, 2)
        h = Regular(arena, frozenset(arena.rows[0].x))
        equal(base.order, h.order)
        after = sorted(h.cnf, key=lambda c: tuple(map(abs, c)))
        changes = {
            i
            for a, b in zip(shape, after, strict=True)
            for i, j in zip(a, b, strict=True)
            if i != j
        }
        equal(changes, {-i for i in changes})
        equal(len(changes), 2 * x.bit_count())
        equal(
            sum(
                i != j
                for a, b in zip(shape, after, strict=True)
                for i, j in zip(a, b, strict=True)
            ),
            len(changes),
        )
        for u in arena.rows:
            disabled(u)
        no_model(arena)
        no_model(h)
        if x in g.attractor():
            pi = h.short(x)
            data = encode(tuple(pi.lines))
            checked = replay(h.cnf, data)
            print(
                "Regular start, variables, clauses, lines, bytes, width",
                x,
                h.n,
                len(h.cnf),
                len(pi.lines),
                len(data),
                checked.width,
            )


def local() -> None:
    """Read the actual incoming label bits, including rollover and inactive copies."""
    game = Game(
        ((1, 0, 2, 0), (1, 2, 0, 0), (0, 1, 2, 0), (3, 3, 3, 3)), frozenset({3})
    )
    arena = Arena(game, 0, 3, 1, 2)
    u = arena.rows[1]
    for other in arena.rows:
        disabled(other)
    queries = 0
    for state, age, c0, c1 in product(
        (None, 0, 1, 2), range(1 << arena.clock), BINARY, BINARY
    ):
        live = state is not None
        demands = [
            u.power,
            u.live if live else -u.live,
            *signed(u.x, state or 0),
            *signed(u.age, age),
            *signed(u.reply, c0 + 2 * c1),
        ]
        selected = {0: 2, 1: 4}
        demands.extend(
            a if selected[b] == i else -a for (b, i), (a, _) in u.edges.items()
        )
        outputs: list[int] = []
        for b, c in enumerate((c0, c1)):
            v = arena.rows[selected[b]]
            next_state = game.step(state, b, c) if state is not None else 0
            outputs.extend(
                [
                    v.power,
                    v.live if live else -v.live,
                    *signed(v.x, next_state),
                    *signed(v.age, age + 1 if live else 0),
                ]
            )
        # A satisfying extension exists, and no wrong bit is possible.
        clauses = [*u.clauses(), *((lit,) for lit in demands)]
        f = Formula.padded(arena.n, clauses)
        flags = tuple(range(arena.n + 1, arena.n + len(outputs)))
        differs = chain(u.power, (tuple(-x for x in outputs), flags))
        wrong = Formula.padded(flags[-1], [*clauses, *differs])
        require(solve(f, f.free) and not solve(wrong, wrong.free))
        queries += 1
    print("Local successor checks", queries)


def blocks() -> None:
    """Vary the number of bits covered by each indicator on the same game."""
    game = Game(
        tuple((x - 1, x - 1, x, x) if x else (0, 0, 0, 0) for x in range(8)),
        frozenset({0}),
    )
    equal(safe(game), set())
    for block in (1, 2, 3):
        arena = Arena(game, 7, 2, 2, block)
        pi = Proof(arena.cnf)
        arena.short(pi, 7)
        checked = replay(arena.cnf, encode(tuple(pi.lines)))
        require(checked.width <= 2 * len(arena.rows[0].conditions(7)) + 2)
        print(
            "Bits per indicator, variables, lines, width",
            block,
            arena.n,
            len(pi.lines),
            checked.width,
        )


def main() -> None:
    """Exercise both outcomes of the game, with and without bounded occurrences."""
    tiny()
    local()
    switches()
    blocks()


if __name__ == "__main__":
    main()
