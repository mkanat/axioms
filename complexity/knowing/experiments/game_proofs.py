"""Build a resolution derivation from an attractor, with no weakening rule."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from .books import Clause
    from .prefix_proofs import Proof
    from .resolution_games import Arena


def exclude(pi: Proof, decisions: Clause, clauses: list[Clause]) -> Clause:
    """Run unit propagation and derive a subclause of the negated decisions.

    A reason contains the propagated literal and only negations of decisions.
    Each substitution below writes one resolution with a named pivot.
    """
    known: dict[int, Clause | None] = dict.fromkeys(decisions)
    while True:
        before = len(known)
        for original in clauses:
            if any(x in known for x in original):
                continue
            free = [x for x in original if -x not in known]
            if len(free) > 1:
                continue
            line = original
            for x in original:
                source = known.get(-x)
                if source is not None:
                    line = pi.resolve(line, source, x)
            pi.get(line)
            if not free:
                require(all(-x in decisions for x in line), decisions, line)
                return line
            (y,) = free
            require(y in line and all(x == y or -x in decisions for x in line))
            known[y] = line
        require(len(known) > before, decisions, "unit propagation stalled")


def refute(arena: Arena, pi: Proof) -> None:
    """Use only exclusions of earlier positions at each step."""
    won = arena.game.attractor()
    require(arena.start in won)
    ban: dict[tuple[int, int], Clause] = {}
    for x, b in won.items():
        for i, u in enumerate(arena.rows):
            decisions = u.conditions(x)
            if b is None:
                ban[(i, x)] = exclude(pi, decisions, u.local)
                continue
            replies: list[Clause] = []
            for c in (0, 1):
                y = arena.game.step(x, b, c)
                current = (*decisions, u.reply[b] if c else -u.reply[b])
                choices: list[Clause] = []
                for (challenge, j), (a, edge) in u.edges.items():
                    if challenge != b:
                        continue
                    clauses = [*u.local, *edge, *arena.rows[j].decoder, ban[(j, y)]]
                    choices.append(exclude(pi, (*current, a), clauses))
                replies.append(exclude(pi, current, [*u.lists[b], *choices]))
            ban[(i, x)] = exclude(pi, decisions, replies)
        if x == arena.start:
            break
    goal = [*arena.units, *arena.rows[0].decoder, ban[(0, arena.start)]]
    equal(exclude(pi, (), goal), ())
