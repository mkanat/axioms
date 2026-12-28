"""Verify the finite parts of the four-Entity description classification."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import gcd, isqrt

type Lengths = tuple[int, ...]
type Order = tuple[int, ...]
type Sheet = tuple[int, ...]

EDGES = tuple(combinations(range(4), 2))
INCIDENT = tuple(
    (i, j)
    for i, j in combinations(range(6), 2)
    if not set(EDGES[i]).isdisjoint(EDGES[j])
)
TRIANGLES = tuple(
    tuple(EDGES.index(e) for e in combinations(triple, 2))
    for triple in combinations(range(4), 3)
)
RELABELINGS = tuple(
    tuple(EDGES.index(tuple(sorted((p[i], p[j])))) for i, j in EDGES)
    for p in permutations(range(4))
)

# Each tuple gives the successive ranks of AB, AC, AD, BC, BD, CD.
TWO_LEVEL = ("000011", "001101", "001111")
THREE_LEVEL = ("001201", "002112", "002212", "011122", "012221")


def ordering(lengths: Lengths) -> Order:
    """Replace increasing distinct lengths by the ranks 0, 1, ..."""
    rank = {x: i for i, x in enumerate(sorted(set(lengths)))}
    return tuple(rank[x] for x in lengths)


def individual(order: Order) -> Sheet:
    """Restrict to the twelve comparisons sharing an endpoint."""
    return tuple((order[i] > order[j]) - (order[i] < order[j]) for i, j in INCIDENT)


def relabeled(orders: set[Order]) -> set[Order]:
    """Close a set of examples under all 24 relabelings."""
    return {tuple(order[i] for i in p) for order in orders for p in RELABELINGS}


def patterns(codes: tuple[str, ...]) -> set[Order]:
    """Read a list of representative rank strings and include all relabelings."""
    return relabeled({tuple(map(int, code)) for code in codes})


def line_orders() -> set[Order]:
    """Exhibit all 25 Orderings per orientation predicted by the gap analysis."""
    examples = {
        ordering((a, a + b, a + b + c, b, b + c, c))
        for a, b, c in product(range(1, 6), repeat=3)
    }
    if len(examples) != 25:
        raise ValueError("Incomplete line witnesses")
    return relabeled(examples)


def twice_gram_determinant(x: Lengths) -> int:
    """Return the determinant of twice the Gram matrix, using A as origin."""
    a, b, c, d, e, f = x
    u, v, w = a + b - d, a + c - e, b + c - f
    return 8 * a * b * c + 2 * u * v * w - 2 * (a * w * w + b * v * v + c * u * u)


def planar(x: Lengths) -> bool:
    """Check nonnegative principal minors and rank at most two."""
    a, b, c, d, e, f = x
    return (
        min(x) > 0
        and 4 * a * b >= (a + b - d) ** 2
        and 4 * a * c >= (a + c - e) ** 2
        and 4 * b * c >= (b + c - f) ** 2
        and twice_gram_determinant(x) == 0
    )


def planar_orders() -> set[Order]:
    """Generate rational planar witnesses, starting with small rectangular grids."""
    points = tuple(product(range(6), repeat=2))
    examples: set[Order] = set()
    for h, k in ((1, 1), (2, 1), (3, 1), (3, 2), (4, 1), (4, 3), (5, 1), (5, 2)):
        squared = {
            (p, q): h * (p[0] - q[0]) ** 2 + k * (p[1] - q[1]) ** 2
            for p, q in combinations(points, 2)
        }
        for labels in combinations(points, 4):
            if labels[0][0] or min(p[1] for p in labels):
                continue
            examples.add(
                ordering(tuple(squared[pair] for pair in combinations(labels, 2)))
            )

    # Additional squared lengths in AB, AC, AD, BC, BD, CD order.
    for x in (
        (1, 1, 4, 4, 4, 6),
        (2, 2, 3, 8, 2, 8),
        (4, 4, 16, 15, 16, 16),
        (4, 4, 10, 10, 4, 9),
        (13, 13, 26, 36, 13, 25),
        (17, 17, 48, 48, 23, 47),
        (24, 36, 46, 36, 134, 134),
        (32, 72, 128, 128, 128, 32),
        (13, 18, 37, 37, 32, 13),
        (8, 48, 80, 80, 68, 68),
        (2, 25, 25, 25, 37, 20),
        (28, 31, 61, 79, 57, 28),
        (1, 1, 2, 4, 2, 4),
        (15, 16, 60, 16, 60, 16),
        (39, 41, 65, 116, 65, 39),
    ):
        if not planar(x):
            raise ValueError(x)
        examples.add(ordering(x))
    return relabeled(examples)


def ultrametric(order: Order) -> bool:
    """Test for a tied maximum in each triangle."""
    for indices in TRIANGLES:
        sides = [order[i] for i in indices]
        if sides.count(max(sides)) == 1:
            return False
    return True


def cubic(p: int, q: int, r: int) -> int:
    """Evaluate F from the arithmetic calculation."""
    return p * (p - q) ** 2 + q * r**2 - 3 * p * q * r


def verify_polynomials() -> None:
    """Test the determinant identities at four values per variable, enough for cubics."""
    for a, b, c in product(range(4), repeat=3):
        levels = (a, b, c)
        quadratic = a * a - 4 * a * b + b * b
        formulas = (
            a * quadratic,
            (a + b) * (a * a - 3 * a * b + b * b),
            b * quadratic,
            cubic(a, b, c),
            a * a * b + b * b * c + a * c * c - 5 * a * b * c,
            cubic(c, a, b),
            cubic(b, c, a),
            cubic(c, b, a),
        )
        for code, expected in zip(TWO_LEVEL + THREE_LEVEL, formulas, strict=True):
            lengths = tuple(levels[int(digit)] for digit in code)
            if twice_gram_determinant(lengths) != -2 * expected:
                raise ValueError("Unexpected polynomial", code, levels)


def small_fractions(a: int, b: int) -> set[tuple[int, int]]:
    """Complete the two descents by checking the bounded numerators and denominators."""
    result: set[tuple[int, int]] = set()
    for v in range(1, isqrt(4000) + 1):
        n = v * v
        for m in range(-4000, 4001):
            if gcd(m, n) != 1:
                continue
            value = m * (m * m + a * m * n + b * n * n)
            if value >= 0 and isqrt(value) ** 2 == value:
                result.add((m, n))
    return result


def all_orders() -> set[Order]:
    """Enumerate all weak rankings of six labeled differences."""
    return {
        x for r in range(1, 7) for x in product(range(r), repeat=6) if len(set(x)) == r
    }


def classify() -> tuple[dict[Order, int], dict[Sheet, int]]:
    """Assign a cost to each Ordering and each individual sheet."""
    orders = all_orders()
    lines = line_orders()
    planes = planar_orders() - lines
    ultra = {x for x in orders if ultrametric(x)}
    two, three = patterns(TWO_LEVEL), patterns(THREE_LEVEL)
    costs: dict[Order, int] = {}
    for group, cost in ((lines, 2), (planes, 3), (three, 4), (two, 5), (ultra, 5)):
        if not group.isdisjoint(costs):
            raise ValueError("Overlapping classes")
        costs.update(dict.fromkeys(group, cost))
    if costs.keys() != orders:
        raise ValueError("Unclassified Orderings", orders - costs.keys())

    completions: dict[Sheet, list[Order]] = defaultdict(list)
    for x in orders:
        completions[individual(x)].append(x)
    balanced = {individual(x) for x in patterns(("011110",))}
    sheets: dict[Sheet, int] = {}
    for sheet, group in completions.items():
        best = min(costs[x] for x in group)
        if sheet in balanced:
            if len(group) != 3 or not all(x in ultra for x in group):
                raise ValueError(sheet)
            best = 4
        elif best > 3 and len(group) != 1:
            raise ValueError("Additional hard cases", group)
        sheets[sheet] = best
    return costs, sheets


def main() -> None:
    """Check the finite tables and print counts by cost."""
    verify_polynomials()
    for a, b, expected in ((17, 16, {-16, -4, -1, 0, 4}), (22, -7, {-7, 0, 1})):
        if small_fractions(a, b) != {(m, 1) for m in expected}:
            raise ValueError("Unexpected small fractions", a, b)
        for x in expected:
            value = x * (x * x + a * x + b)
            if value and (x * x - b) ** 2 not in {4 * value * y for y in expected}:
                raise ValueError("Small solution left the table", a, b, x)
    costs, sheets = classify()
    print("Costs", 2, 3, 4, 5)
    for name, counts in (
        ("All Orderings", Counter(costs.values())),
        ("Strict Orderings", Counter(v for x, v in costs.items() if len(set(x)) == 6)),
        ("All sheets", Counter(sheets.values())),
        ("Strict sheets", Counter(v for s, v in sheets.items() if 0 not in s)),
    ):
        print(name, *(counts[k] for k in range(2, 6)))


if __name__ == "__main__":
    main()
