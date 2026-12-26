"""Challenge the two proof requirements in section 17.

The exhaustive check enumerates every sound choice of a reply, including
replies with no short derivation in either of the concrete formats.
"""

from __future__ import annotations

import argparse
from collections import Counter
from functools import cache
from itertools import product
from typing import TYPE_CHECKING

from .books import Formula
from .check import equal, require
from .implications import (
    MapSolution,
    Refutation,
    RejectedError,
    maps,
    permits,
    play,
    verify,
)
from .resolution import normalize, saturate

if TYPE_CHECKING:
    from .implications import (
        Batch,
        Packet,
    )


def _table(n: int, truth: int) -> Formula:
    """Use one clause per forbidden assignment, for at most three variables."""
    return Formula.padded(
        n,
        (
            tuple(-(i + 1) if x >> i & 1 else i + 1 for i in range(n))
            for x in range(1 << n)
            if not truth >> x & 1
        ),
    )


def _branches(n: int, m: int, truth: int, stats: Counter[str]) -> int:
    """Explore all permitted paths, using a precomputed truth table."""
    yes = {x for x in range(1 << n) if truth >> x & 1}

    @cache
    def visit(i: int, live: tuple[int, ...]) -> int:
        active = {x % (1 << i) for x in yes}
        equal(bool(active.intersection(live)), bool(yes))
        if len(live) < m or i == 0:
            if i == n:
                equal(bool(yes.intersection(live)), bool(truth))
                return 1
            return visit(i + 1, live + tuple(x | 1 << i for x in live))
        answers = active.intersection(live[:m])
        total = 0
        for j, x in enumerate(live[:m]):
            if answers == {x}:
                stats["forbidden moves"] += 1
            else:
                total += visit(i, live[:j] + live[j + 1 :])
        # A missing packet is allowed to cause rejection on satisfiable instances.
        require(total > 0 or bool(yes))
        return total

    return visit(0, (0,))


def _objection(q: Batch) -> Packet | None:
    """Try a signed substitution first, then search for a refutation."""
    for i, source in enumerate(q):
        for j, target in enumerate(q):
            if i == j:
                continue
            for signs in product((-1, 1), repeat=target.n):
                literals = tuple((k + 1) * sign for k, sign in enumerate(signs))
                if maps(source, target, literals):
                    return MapSolution(i, j, literals)
    for i, f in enumerate(q):
        proof, _ = saturate(normalize(f.clauses))
        if proof is not None:
            return Refutation(i, proof)
    return None


def _record(f: Formula, m: int, stats: Counter[str]) -> tuple[Packet, ...]:
    """Supply proof packets and keep the exact choices for replay."""
    packets: list[Packet] = []

    def offer(q: Batch) -> Packet | None:
        move = _objection(q)
        if move is not None:
            require(permits(q, move))
            answers = [bool(a.solutions()) for a in q]
            require(not answers[move.index] or sum(answers) > 1)
            packets.append(move)
            stats[type(move).__name__] += 1
        return move

    result = play(f, m, offer)
    equal(result is None, not f.solutions())
    require(result is None or result in f.solutions())
    equal(verify(f, m, packets), result is None)
    stats["checked runs"] += 1
    return tuple(packets)


def _corrupt(stats: Counter[str]) -> None:
    """Swap, omit, truncate and forge entries of an actual proof."""
    f = Formula.padded(4, ((2, 3), (2, -3), (-2, 4), (-2, -4)))
    packets = _record(f, 2, stats)
    require(any(isinstance(x, MapSolution) for x in packets))
    require(any(isinstance(x, Refutation) for x in packets))
    for i, move in enumerate(packets):
        junk: tuple[Packet, ...] = (
            MapSolution(0, 0, (1, 2, 3, 4)),
            MapSolution(0, 1, ()),
            MapSolution(0, 1, (1, 2, 3, 5)),
            Refutation(-1, b""),
            Refutation(2, b""),
            Refutation(0, b"I 1 0\n"),
        )
        if isinstance(move, Refutation):
            junk += (Refutation(move.index, move.data[:-1]),)
        for fake in junk:
            require(not verify(f, 2, (*packets[:i], fake, *packets[i + 1 :])))
            stats["rejected transcripts"] += 1
        require(not verify(f, 2, packets[:i]))
        stats["rejected transcripts"] += 1
    require(not verify(f, 2, (*packets, *packets)))
    require(not verify(Formula(4, ()), 2, packets))
    require(not verify(f, 2, reversed(packets)))
    stats["rejected transcripts"] += 3
    stats["example mappings"] = sum(isinstance(p, MapSolution) for p in packets)
    stats["example proofs"] = len(packets) - stats["example mappings"]


def main() -> None:
    """Run the small examples, including all three-bit functions with --slow."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slow", action="store_true")
    args = parser.parse_args()
    stats: Counter[str] = Counter()
    for n in range(1, 4 if args.slow else 3):
        for truth in range(1 << (1 << n)):
            f = _table(n, truth)
            for m in range(1, 2**n + 2):
                stats["sound paths"] += _branches(n, m, truth, stats)
                try:
                    _record(f, m, stats)
                except RejectedError:
                    require(bool(truth))
                    stats["no proof offered"] += 1
            stats["truth tables"] += 1
    _corrupt(stats)
    for k, v in sorted(stats.items()):
        print(k, v)


if __name__ == "__main__":
    main()
