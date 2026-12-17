"""Finite checks of the padding erasure guarantee and the row correlation test."""

from __future__ import annotations

from itertools import combinations, permutations, product

from .check import equal, require


def erasures(u: int) -> tuple[int, int]:
    """Try every erasure pattern through size u and one obstruction of size u+1."""
    symbols = tuple(range(2 * u))
    arcs = tuple(permutations(symbols, 2))
    cuts = [
        frozenset(product(left, set(symbols).difference(left)))
        for left in combinations(symbols, u)
    ]
    for c in cuts:
        equal(len(c), u**2)
        require(all(b != e for (_, b), (e, _) in product(c, repeat=2)))
    total = 0
    for k in range(u + 1):
        for lost in combinations(arcs, k):
            chosen = sorted(set(symbols).difference(x for x, _ in lost))[:u]
            available = frozenset(product(chosen, set(symbols).difference(chosen)))
            equal(len(available), u**2)
            require(available.isdisjoint(lost), lost)
            total += 1
    cycle = {(i, (i + 1) % (u + 1)) for i in range(u + 1)}
    require(all(cycle.intersection(c) for c in cuts))
    return total, len(cuts)


def correlations(width: int, height: int) -> tuple[int, int, int]:
    """Compare total column energy, pairwise dot products and the clique bound."""
    good = total = missed = 0
    for rows in product(range(1 << width), repeat=height):
        dots = [width - 2 * (a ^ b).bit_count() for a, b in combinations(rows, 2)]
        sums = [sum(1 if x >> i & 1 else -1 for x in rows) for i in range(width)]
        value = sum(z * z for z in sums)
        common = sums.count(height)
        equal(value, height * width + 2 * sum(dots))
        require(value >= common * height**2)
        for side in range(1, 4 * common + 1):
            total += 1
            if 8 * max(dots) <= side:
                good += 1
                require(side * height <= 8 * width, rows, side)
            elif side * height > 8 * width:
                missed += 1
    require(0 < good < total)
    require(missed > 0)
    return total, good, missed


def main() -> None:
    """Report exact counts and controls beyond the stated hypotheses."""
    for i in range(1, 5):
        print("Block width, erasures and maximum cuts", i, erasures(i))
    print("Matrix scales, passes, violations without the test", correlations(4, 4))


if __name__ == "__main__":
    main()
