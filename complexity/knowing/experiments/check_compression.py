"""Exercise both collision certificates and the resulting SAT search.

The finite encoders use truth tables or CaDiCaL. Only their output
strings and the public list format are visible to the collision checker.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache, partial
from itertools import combinations, permutations, product, starmap
from math import comb, perm
from typing import TYPE_CHECKING

from .against_sat import solve
from .check import equal, require
from .check_shrink import dnf
from .shrink import search
from .wrong import Projection, shortlist

if TYPE_CHECKING:
    from collections.abc import Callable

    from .books import Formula

type Row = tuple[int, ...]
type Encode = Callable[[Row], str]
ARITY = 2
LABELS = 4


@dataclass(frozen=True)
class Packet:
    """Two equal-length lists of positions and the slot in the first one."""

    left: Row
    right: Row
    slot: int

    def check(self, classes: Row, encode: Encode) -> int | None:
        """Check a singleton exclusion without consulting individual answers."""
        a, b, j = self.left, self.right, self.slot
        if not 0 <= j < len(a) or len(a) != len(b):
            return None
        if any(not 0 <= k < len(classes) for k in a + b):
            return None
        x = a[j]
        if a.count(x) != 1 or x in b:
            return None
        if any(classes[k] != classes[x] for k in a + b):
            return None
        return x if encode(a) == encode(b) else None


def collide(m: int, t: int, encode: Encode) -> Packet | None:
    """Exponential proof search. Use the first repeated output on subsets."""
    seen: dict[str, Row] = {}
    for a in combinations(range(m), t):
        s = encode(a)
        if s in seen:
            b = seen[s]
            return Packet(a, b, next(i for i, x in enumerate(a) if x not in b))
        seen[s] = a
    return None


def vectors(count: Counter[str]) -> None:
    """Exhaustively test mixed inputs, repeated slots and arbitrary off-promise bits."""
    groups = (0,) * LABELS
    positions = range(LABELS)
    labels = {tuple(int(i == j) for j in positions): i for i in positions}
    for t in (1, 2, 3):
        rows = tuple(product(positions, repeat=t))
        packets = tuple(starmap(Packet, product(rows, rows, range(t))))
        for answers in product((0, 1), repeat=LABELS):
            for exceptional in (0, 1):
                bits = tuple(int(v == exceptional) for v in answers)
                # Honor exactly the two promised Hamming weights. Even at a
                # larger weight the output is allowed to coincide with zero.
                table = {a: str(int(sum(bits[i] for i in a) == 1)) for a in rows}
                for pkt in packets:
                    x = pkt.check(groups, table.__getitem__)
                    count["trials"] += 1
                    if x is not None:
                        require(x != labels.get(bits), pkt, answers, exceptional)
                        count["accepted"] += 1
                if t > 1:
                    collision = collide(LABELS, t, table.__getitem__)
                    if collision is None:
                        raise ArithmeticError("Too many subsets for one bit")
                    require(collision.check(groups, table.__getitem__) is not None)

    # These guesses would prove a false statement without the indicated check.
    def only_one(a: Row) -> str:
        return str(int(a.count(0) == 1))

    def any_output(_: Row) -> str:
        return ""

    equal(only_one((0, 0)), only_one((1, 1)))
    equal(Packet((0, 0), (1, 1), 0).check(groups, only_one), None)
    equal(Packet((0, 1), (0, 2), 0).check(groups, only_one), None)
    equal(Packet((0,), (1,), 0).check((0, 1), any_output), None)
    for pkt in (
        Packet((), (), 0),
        Packet((0,), (1, 2), 0),
        Packet((0,), (1,), -1),
        Packet((0,), (-1,), 0),
        Packet((0,), (4,), 0),
        Packet((0,), (1,), 1),
    ):
        equal(pkt.check(groups, any_output), None)


def counting(count: Counter[str]) -> None:
    """Identify every pair of distinct supports in turn. Each must permit a proof."""
    for m in range(1, 9):
        for t in range(1, m + 1):
            groups = (0,) * m
            sets = tuple(combinations(range(m), t))
            equal(len(sets), comb(m, t))
            for i, a in enumerate(sets):
                for b in sets[:i]:
                    lookup = {a: "", b: ""}
                    j = next(k for k, x in enumerate(a) if x not in b)
                    equal(Packet(a, b, j).check(groups, lookup.__getitem__), a[j])
                    count["merged supports"] += 1
            image = {tuple(sorted(a)) for a in permutations(range(m), t)}
            equal(len(image), comb(m, t))
            count["permutations"] += perm(m, t)


@lru_cache(maxsize=128)
def sat(f: Formula) -> bool:
    """Simulate the encoder. The search sees one bit per pair of questions."""
    return solve(f, f.free)


def listing(
    p: Projection, count: Counter[str], *, exceptional: bool
) -> tuple[int, ...]:
    """Ask for equality at a label in the OR case, inequality in the AND case."""

    def reject(masks: Row) -> int:
        questions = tuple(
            p.label_question(masks, z, equal=exceptional) for z in range(LABELS)
        )

        def encode(a: Row) -> str:
            # Parity distinguishes zero exceptional answers from one, with
            # either polarity. Its value on two exceptions is unrestricted.
            return str(sum(sat(questions[i]) for i in a) % 2)

        pkt = collide(LABELS, ARITY, encode)
        if pkt is None:
            raise ArithmeticError("Six pairs must collide in one bit")
        removed = pkt.check((0,) * LABELS, encode)
        if removed is None:
            raise ArithmeticError("Collision did not pass verification")
        count["OR exclusions" if exceptional else "AND exclusions"] += 1
        return removed

    return shortlist(p.bits, 2, reject)


def end_to_end(count: Counter[str]) -> None:
    """Keep the unique output even when many different witnesses give that output."""
    roots = (1, 4, 9, 12, 17, 20, 25, 28)
    # Every combination of the four extensions for each prefix works.
    p = Projection(dnf(5, sum(1 << x for x in roots)), 3, 2)
    target = 1 | (4 << 3)
    for exceptional in (False, True):
        kept = listing(p, count, exceptional=exceptional)
        require(target in kept)
        require(len(kept) < 1 << p.bits)
        count["unique projections"] += 1

    for exceptional in (False, True):
        supply = partial(listing, count=count, exceptional=exceptional)

        for n, words in (
            (2, range(16)),
            (3, (0, 1, 7, 31, 127)),
            (4, (1, 1 << 15, 0x3AAA, 0xFFFF)),
        ):
            for truth in words:
                found = search(dnf(n, truth), supply)
                if found is None:
                    equal(truth, 0)
                else:
                    require(truth >> found & 1)
                count["SAT searches"] += 1


def main() -> None:
    """Keep the proof search and the independent truth checks separate."""
    count: Counter[str] = Counter()
    vectors(count)
    counting(count)
    end_to_end(count)
    print(dict(count))
    print("CaDiCaL calls in encoder simulation", sat.cache_info().misses)


if __name__ == "__main__":
    main()
