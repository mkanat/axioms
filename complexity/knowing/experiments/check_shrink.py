"""Adversarial tests of projected lists and repeated circuit restriction.

CaDiCaL and exhaustive truth tables simulate the two conditional hypotheses.
No simulation is used by the constructors.
"""

from __future__ import annotations

import argparse
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from typing import TYPE_CHECKING

from .affine import Fiber, cover, greedy, label
from .against_sat import solve
from .check import equal, require
from .saving import Build, Program
from .shrink import Menu, search, step
from .wrong import Projection, listing, shortlist

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .books import Formula


LABELS = 4
MIN_STEPS = 2


def dnf(n: int, truth: int) -> Program:
    """Print a supplied small truth table as a circuit."""
    b = Build(n)
    terms = [
        b.fold("&", (v if x >> i & 1 else b.neg(v) for i, v in enumerate(b.x)))
        for x in range(1 << n)
        if truth >> x & 1
    ]
    return b.finish(b.fold("|", terms))


def _labels(s: tuple[int, ...], c: tuple[int, ...]) -> set[int]:
    return {label(c, x) for x in s}


def overlapping(count: Counter[str]) -> None:
    """Include equal groups. Each copy charges its own pairs."""
    groups = tuple(combinations(range(8), 4))
    for pair in combinations_with_replacement(groups, 2):
        c = greedy(3, 2, pair)
        images = [_labels(s, c) for s in pair]
        collisions = sum(
            label(c, x) == label(c, y) for s in pair for x, y in combinations(s, 2)
        )
        require(collisions * 4 <= 2 * 6)
        require(sum(map(len, images)) > LABELS)
        for s in pair:
            require(any(f.target in _labels(s, f.columns) for f in cover(3, 2, pair)))
        count["overlaps"] += 1
    maps = cover(3, 2, groups)
    require(1 < len(maps) <= len(groups).bit_length())
    for s in groups:
        require(any(f.target in _labels(s, f.columns) for f in maps))
    count["fibers for 70 groups"] = len(maps)


def menus(count: Counter[str]) -> None:
    """Try every binary 2 by 3 matrix, including every rank failure."""
    for columns in product(range(4), repeat=3):
        full = len({label(columns, x) for x in range(8)}) == LABELS
        if not full:
            try:
                Fiber.build(columns, 2, 0)
            except ValueError:
                count["low rank"] += 1
                continue
            raise ArithmeticError("Expected rank rejection")
        for z in range(4):
            f = Fiber.build(columns, 2, z)
            for k in range(3, 6):
                expected = {x for x in range(1 << k) if label(columns, x) == z}
                equal(len(expected), 1 << (k - 2))
                equal({f.generate(k, x) for x in range(1 << (k - 2))}, expected)
                count["fibers"] += 1
    branches = tuple(
        Fiber.build((5, 1, 7, 0, 6, 0)[:j], 3, z) for j, z in ((4, 2), (5, 3), (6, 6))
    )
    for k in range(6, 9):
        for num in range(1, 4):
            menu = Menu(k, 3, branches[:num])
            expected = {y for y in range(1 << k) if menu.contains(y)}
            equal({menu.generate(x) for x in range(1 << k - 1)}, expected)
            for i in range(k):
                p = menu.compose(Program(k, (), i + 2))
                equal(
                    p.table(),
                    sum((menu.generate(x) >> i & 1) << x for x in range(1 << p.n)),
                )
            count["menus"] += 1


def reject_at(y: int, seed: int, masks: tuple[int, ...]) -> int:
    """Return a wrong answer, choosing a new pattern at each call."""
    true = sum(((y & q).bit_count() & 1) << i for i, q in enumerate(masks))
    return true ^ (1 + seed % ((1 << len(masks)) - 1))


def prune(count: Counter[str], n: int) -> None:
    """Run all small true outputs, varying the wrong replies."""
    for t in range(1, 4):
        for x in range(1 << n):

            def answer(q: tuple[int, ...], t: int = t, x: int = x) -> int:
                equal(len(q), t)
                count["exclusions"] += 1
                return reject_at(x, count["exclusions"] + sum(q), q)

            proposed = shortlist(n, t, answer)
            require(x in proposed and len(proposed) < 1 << (2 * t))
            count["hidden strings"] += 1


def packed(s: tuple[int, ...], j: int) -> int:
    """Form a compact proposed output in increasing order."""
    return sum(p << (j * i) for i, p in enumerate(s))


@cache
def solutions(p: Program) -> tuple[int, ...]:
    """Exponential reference used only on small instances."""
    table = p.table()
    return tuple(x for x in range(1 << p.n) if table >> x & 1)


@cache
def prefixes(p: Program, j: int) -> tuple[int, ...]:
    """Count distinct extensions, forgetting witnesses."""
    return tuple(sorted({x % (1 << j) for x in solutions(p)}))


def questions(count: Counter[str], *, slow: bool) -> None:
    """Compare the compiled parity questions with independent existential tests."""
    for table in range(16) if slow else (0, 1, 6, 13, 15):
        p = dnf(2, table)
        for j in (1, 2):
            for a in (1, 2):
                proj = Projection(p, j, a)
                ys = [packed(s, j) for s in combinations(prefixes(p, j), a)]
                for q in range(1 << proj.bits):
                    f = proj.question(q)
                    equal(solve(f, f.free), any((q & y).bit_count() & 1 for y in ys))
                    count["CNF comparisons"] += 1

    def adversary(fs: tuple[Formula, ...]) -> int:
        replies = sum(int(solve(f, f.free)) << i for i, f in enumerate(fs))
        count["simulated batches"] += 1
        return replies ^ (1 + count["simulated batches"] % ((1 << len(fs)) - 1))

    p = Program(6, (), 1)
    for j in (1, 2):
        proj = Projection(p, j, 1 << j)
        for t in (1, 2):
            require(packed(prefixes(p, j), j) in listing(t, adversary)(proj))
            count["many witnesses"] += 1
    for truth in (0, 32, 64, 124):
        p = dnf(3, truth)
        x = search(p, listing(1, adversary))
        require(x in solutions(p) if truth else x is None)
        count["searches from comparisons"] += 1


def end_to_end(count: Counter[str]) -> None:
    """Check the four-bit example in the paper, with the smaller selector budget."""

    def adversary(fs: tuple[Formula, ...]) -> int:
        count["example batches"] += 1
        (f,) = fs
        return int(not solve(f, f.free))

    winners = (2, 4, 6, 8, 9, 10)
    p = dnf(4, sum(1 << x for x in winners))
    supply = listing(1, adversary)
    m = step(p, 2, supply)
    if not isinstance(m, Menu):
        raise TypeError("The example should require one restriction")
    equal(
        tuple((f.columns, f.target) for f in m.branches),
        (((1, 2, 3), 0), ((0, 1, 2, 0), 0)),
    )
    equal({m.generate(x) for x in range(8)}, {0, 1, 7, 8, 9, 15})
    q = m.compose(p)
    equal(solutions(q), (2, 6, 7))
    x = step(q, 2, supply)
    if not isinstance(x, int):
        raise TypeError("The example should return a witness")
    equal(m.generate(x), 9)


def repeated(count: Counter[str], n: int) -> None:
    """Keep the actual threshold. Include bad counts, decoys and duplicates."""
    r = 1 + (n * n - 1).bit_length()
    size = 1 << r

    def supply(proj: Projection) -> Iterator[int]:
        count["count guesses"] += 1
        k, j, a = proj.program.n, proj.j, proj.a
        active = prefixes(proj.program, j)
        if a == len(active):
            yield packed(active, j)
            count["exact guesses"] += 1
        yield -1
        yield 1 << proj.bits
        if a == size and j == k and not active:
            bad = packed(tuple(range(size)), j)
            yield bad
            yield bad
        if a == size + 1 and j > r:
            yield packed(tuple(range(1, a + 1)), j)

    for p in (Program(n, (), 0), Program(n, (), n + 1)):
        chain = 0
        current = p
        while isinstance(result := step(current, r, supply), Menu):
            chain += 1
            nxt = result.compose(current)
            overhead = len(nxt.gates) - len(current.gates)
            require(overhead <= 10 * current.n**2 * len(result.branches))
            for x in range(1 << nxt.n):
                equal(nxt.counter(x) & 1, current.counter(result.generate(x)) & 1)
            equal(bool(solutions(nxt)), bool(solutions(current)))
            count["assignments through maps"] += 1 << nxt.n
            current = nxt
        require(chain >= MIN_STEPS, chain, n, p)
        count["restrictions"] += chain
        y = search(p, supply)
        require(y in solutions(p) if solutions(p) else y is None)


def main() -> None:
    """Exercise the numerical bounds, the actual circuits and both oracles."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slow", action="store_true")
    args = parser.parse_args()
    count: Counter[str] = Counter()
    overlapping(count)
    menus(count)
    prune(count, 7 if args.slow else 6)
    questions(count, slow=args.slow)
    end_to_end(count)
    repeated(count, 14 if args.slow else 11)
    print(dict(count))


if __name__ == "__main__":
    main()
