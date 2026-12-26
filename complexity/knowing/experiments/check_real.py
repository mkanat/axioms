"""Finite checks of the arguments in Monotone Real Circuits with Large Fan-in."""

from __future__ import annotations

from collections import Counter
from itertools import combinations_with_replacement, product
from math import comb

from .check import equal, require


def contained(a: int, b: int) -> bool:
    """Inclusion between two sets of cells."""
    return a & b == a


def repetitions() -> None:
    """Spread after conditioning, including collisions and empty residuals."""
    cells = range(8)
    r, width = 2, 2
    copies = r ** (width + 1)
    families = repeated = 0
    for members in combinations_with_replacement(range(7), 4):
        families += 1
        mass = {
            c: r ** c.bit_count() * sum(contained(c, x) for x in members) for c in cells
        }
        peak = max(cells, key=mass.__getitem__)
        residuals = [x ^ peak for x in members if contained(peak, x)]
        require(len(residuals) > 0)
        repeated += int(len(set(residuals)) < len(residuals))
        _tags(residuals, r, copies)
    equal(families, comb(10, 4))
    require(0 < repeated < families)
    print(f"{families} families, {repeated} with repeated residuals")


def _tags(residuals: list[int], r: int, copies: int) -> None:
    cells = range(8)
    tagged = tuple(
        x | (1 << (3 + j))
        for j, x in enumerate(a for a in residuals for _ in range(copies))
    )
    equal(len(set(tagged)), len(tagged))
    # Any subset with two different tags has zero mass.
    for c in cells:
        bound = len(residuals)
        require(sum(contained(c, x) for x in residuals) * r ** c.bit_count() <= bound)
        for tag in range(-1, len(tagged)):
            request = c if tag < 0 else c | (1 << (tag + 3))
            count = sum(contained(request, x) for x in tagged)
            require(count * r ** request.bit_count() <= len(tagged))
    # Each qualifying tagged copy succeeds with independent probability 1/3
    # conditional on the three original cells. Clear all denominators.
    tagged_hits = original_hits = 0
    for y in cells:
        eligible = sum(contained(x, y) for x in residuals) * copies
        weight = 2 ** (3 - y.bit_count()) * 3 ** (len(tagged) - eligible)
        tagged_hits += weight * (3**eligible - 2**eligible)
        original_hits += weight * 3**eligible * (eligible > 0)
    require(tagged_hits <= original_hits)


type Wire = tuple[int, ...]


def _evaluate(wires: list[Wire], sources: tuple[int, ...]) -> Wire:
    domain = range(len(wires[0]))
    return tuple(
        max(
            2 * wires[sources[0]][x] - 3,
            min(6, sum(wires[j][x] for j in sources) - 1),
        )
        for x in domain
    )


def _approximate(g: Wire, keys: list[int], tolerance: int) -> tuple[Wire, int]:
    domain = range(len(g))
    comparisons = 0
    # Distribution of the union of two independent Bernoulli(1/8) sets.
    weights = [15 ** x.bit_count() * 49 ** (9 - x.bit_count()) for x in domain]
    scale = 64**9
    equal(sum(weights), scale)
    quantile: dict[int, int] = {}
    for key in keys:
        counts: Counter[int] = Counter()
        for y in domain:
            counts[g[key | y]] += weights[y]
        below = 0
        for v, count in sorted(counts.items()):
            if 8 * below <= tolerance * scale:
                quantile[key] = v
            below += count
        # Independently test the quantile even at levels with zero mass.
        for v in set(g):
            cost = sum(weights[y] for y in domain if g[key | y] < v)
            equal(quantile[key] >= v, 8 * cost <= tolerance * scale)
            comparisons += 1
    narrow = tuple(max(quantile[k] for k in keys if contained(k, x)) for x in domain)
    return narrow, comparisons


def quantiles() -> None:
    """One approximation per wire, simultaneously valid at every threshold."""
    cells = range(9)
    domain = range(1 << len(cells))
    keys = [x for x in domain if x.bit_count() <= 1]
    # The graphs of affine polynomials over the field with three elements.
    graphs = [
        sum(1 << (3 * i + (a * i + b) % 3) for i in range(3))
        for a, b in product(range(3), repeat=2)
    ]
    raw = [tuple(x >> i & 1 for x in domain) for i in cells]
    exact = raw.copy()
    low: set[int] = set()
    high: set[int] = set()
    comparisons = 0
    for sources, tolerance in (
        ((0, 3, 6), 1),
        ((1, 4, 7), 5),
        ((2, 5, 8), 1),
        ((9, 10, 11, 9), 6),
        ((12, 10, 9), 6),
    ):
        direct, g = _evaluate(exact, sources), _evaluate(raw, sources)
        narrow, checks = _approximate(g, keys, tolerance)
        comparisons += checks
        for x in domain:
            require(any(contained(k, x) and narrow[k] == narrow[x] for k in keys))
            if narrow[x] > g[x]:
                high.add(x)
            if x in graphs and narrow[x] < g[x]:
                low.add(x)
            if x not in high:
                require(narrow[x] <= direct[x])
            if x in graphs and x not in low:
                require(narrow[x] >= direct[x])
        # A union bound at the larger density 1/4, with exact integer weights.
        excess = sum(3 ** (9 - y.bit_count()) for y in domain if narrow[y] > g[y])
        require(8 * excess <= len(keys) * tolerance * 4**9)
        raw.append(narrow)
        exact.append(direct)
    require(0 < len(low) < len(graphs))
    require(0 < len(high) < len(domain))
    print(
        f"{comparisons} threshold checks, {len(low)} low on positives, {len(high)} high on all tables"
    )


def decrease() -> None:
    """One change of sign and two passes over the bits."""
    masks = 0
    for n in range(13):
        levels = set()
        for x in product((0, 1), repeat=n):
            masks += 1
            prefix = [0]
            for v in x:
                prefix.append(prefix[-1] + v)
            z = 1 - prefix[-1]
            levels.add(z)
            for i in reversed(range(n)):
                complement = z + prefix[i]
                equal(complement, 1 - x[i])
                z += x[i]
            equal(z, 1)
        equal(len(levels), n + 1)
    print(f"{masks} inputs, both polarities recovered using one decrease")


if __name__ == "__main__":
    repetitions()
    quantiles()
    decrease()
