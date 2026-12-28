"""Verify the finite parts of the three-answer classification."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, permutations, product

from .four_costs import (
    EDGES,
    INCIDENT,
    RELABELINGS,
    all_orders,
    line_orders,
    planar,
    relabeled,
)

type Question = tuple[int, int, int]
type Facts = tuple[Question, ...]
type Lengths = tuple[int, ...]

WITNESSES: set[Lengths] = {
    (2, 4, 5, 10, 5, 5),
    (1, 1, 1, 1, 1, 3),
    (1, 1, 2, 4, 2, 4),
    (1, 2, 5, 5, 4, 5),
    (3, 4, 4, 13, 13, 4),
}


def normalized(facts: Facts) -> Facts:
    """Find the least relabeling, reversing comparisons when needed."""
    return min(
        tuple(
            sorted(
                (p[i], p[j], c) if p[i] < p[j] else (p[j], p[i], -c)
                for i, j, c in facts
            )
        )
        for p in RELABELINGS
    )


def matches(x: Lengths, facts: Facts) -> bool:
    """Check a list of ranks or squared lengths against the three facts."""
    return all((x[i] > x[j]) - (x[i] < x[j]) == c for i, j, c in facts)


def usable_tie(x: Lengths, facts: Facts) -> bool:
    """Look for a supplied tie whose judge is away from the midpoint."""
    for i, j, c in facts:
        if c == 0:
            pair = tuple(sorted(set(EDGES[i]) ^ set(EDGES[j])))
            if x[EDGES.index(pair)] != 4 * x[i]:
                return True
    return False


type Row = tuple[int, int, int]
type Relation = tuple[int, int, int, int]
LABELS = tuple("ABCD"[i] + "ABCD"[j] for i, j in EDGES)
RELATIONS: tuple[Relation, ...] = (
    (-1, -1, 1, 1),
    (-2, 0, 1, 1),
    (-2, -1, 1, 2),
    (-3, -1, 1, 3),
    (-3, 1, 1, 1),
    (-5, -1, 1, 5),
    (-5, -1, 3, 3),
    (-10, -5, 7, 8),
)
# These cases are handled in the note. Numbers refer to sorted consistent
# representatives only. Check the names to guard against drift.
REMAINING = {
    0: "AB<AC AB<AD AB<BC",
    10: "AB<AC AB<AD AC>CD",
    39: "AB<AC AB=AD BC=CD",
    125: "AB<AC AB<BD AC>AD",
    130: "AB<AC AB<BD AC>CD",
    139: "AB<AC AB=BD AC=CD",
    185: "AB<AC AC>AD AC>BC",
    188: "AB<AC AC>AD BC>BD",
    204: "AB<AC AC>BC AD<BD",
    205: "AB<AC AC>BC AD=BD",
    206: "AB<AC AC>BC AD>BD",
    221: "AB<AC AC>CD AD>BD",
    250: "AB=AC AB=BD AC=CD",
}


def describe(facts: Facts) -> str:
    """Write out the three facts with the labels used in the proof."""
    return " ".join(LABELS[i] + "<=>"[sign + 1] + LABELS[j] for i, j, sign in facts)


def squared_lengths(relation: Relation) -> tuple[Row, ...]:
    """Express all six squared lengths as linear forms in (1,x,y)."""
    a, b, c, d = relation
    if a + b + c + d or relation.count(0) > 1:
        raise ValueError(relation)
    if d:
        points = ((0, 0), (d, 0), (0, d), (-b, -c))
    else:
        points = ((0, 0), (c, 0), (-b, -d), (0, c))
    rows = []
    for (x, y), (u, v) in combinations(points, 2):
        p, q = x - u, y - v
        rows.append((p * p + q * q, p * p - q * q, 2 * p * q))
    return tuple(rows)


def candidates(lines: list[Row]) -> list[Row]:
    """List candidate nearest points to the origin in homogeneous coordinates."""
    points = [(1, 0, 0)]
    for a, b, c in lines:
        points.append((b * b + c * c, -a * b, -a * c))
    for (a, b, c), (d, e, f) in combinations(lines, 2):
        den = b * f - c * e
        if den > 0:
            points.append((den, c * d - a * f, a * e - b * d))
        elif den < 0:
            points.append((-den, a * f - c * d, b * d - a * e))
    return points


def direction(ties: list[Row], normals: list[tuple[int, int]]) -> bool:
    """Test whether all tight inequalities can increase, preserving the ties."""
    fixed = [(b, c) for _, b, c in ties if b or c]
    if fixed:
        u, v = fixed[0]
        if any(u * r != v * s for s, r in fixed):
            return False
        sides = [u * r - v * s for s, r in normals]
        return min(sides) > 0 or max(sides) < 0
    return any(
        all(u * r > v * s or (u * r == v * s and u * s + v * r > 0) for s, r in normals)
        for u, v in normals
    )


def feasible(lengths: tuple[Row, ...], facts: Facts) -> bool:
    """Test an intersection of strict half-planes and lines with the closed disk."""
    ties: list[Row] = []
    strict = list(lengths)
    for i, j, sign in facts:
        a, m, n = lengths[i]
        p, q, r = lengths[j]
        k = sign or 1
        (strict if sign else ties).append((k * (a - p), k * (m - q), k * (n - r)))
    lines = [row for row in ties + strict if row[1] or row[2]]
    for t, x, y in candidates(lines):
        slack = t * t - x * x - y * y
        if slack < 0 or any(a * t + b * x + c * y for a, b, c in ties):
            continue
        if any(a * t + b * x + c * y < 0 for a, b, c in strict):
            continue
        tight = [(b, c) for a, b, c in strict if a * t + b * x + c * y == 0]
        if not tight:
            return True
        if slack > 0:
            return direction(ties, tight)
    return False


def forces(lengths: tuple[Row, ...], facts: Facts, *, individual: bool = False) -> bool:
    """Require a realization and exactly one answer to each target question."""
    if not feasible(lengths, facts):
        return False
    known = {(i, j) for i, j, _ in facts}
    for i, j in combinations(range(6), 2):
        if (i, j) in known or (individual and (i, j) not in INCIDENT):
            continue
        count = 0
        for sign in (1, -1, 0):
            if feasible(lengths, (*facts, (i, j, sign))):
                count += 1
                if count == 2:
                    return False
        if count == 0:
            raise ValueError("Lost a feasible answer", facts)
    return True


def one_relation(facts: Facts) -> Relation | None:
    """Look for a single vector equation forcing the Ordering after these facts."""
    for template in RELATIONS:
        for a, b, c, d in sorted(set(permutations(template))):
            row = (a, b, c, d)
            if forces(squared_lengths(row), facts):
                return row
    return None


def cases(n: int = 3) -> Counter[Facts]:
    """Count possible starts up to relabeling, including contradictions."""
    return Counter(
        normalized(
            tuple((i, j, c) for (i, j), c in zip(questions, answers, strict=True))
        )
        for questions in combinations(INCIDENT, n)
        for answers in product((-1, 0, 1), repeat=n)
    )


def verify_relation(index: int, facts: Facts) -> None:
    """Check a single equation or refer to the case by name in the proof."""
    if index in REMAINING:
        if describe(facts) != REMAINING[index]:
            raise ValueError("Unexpected case", index, facts)
        if index == 185 and not forces(
            squared_lengths((-2, 3, 2, -3)), facts, individual=True
        ):
            raise ValueError("Missing individual answer witness", facts)
    elif one_relation(facts) is None:
        raise ValueError("Missing vector equation", index, facts)


def main() -> None:
    """Verify the coverage of the constructions and count the labeled examples."""
    all_cases = cases()
    orders = sorted(all_orders())
    lines = line_orders()
    planes = relabeled(WITNESSES)
    if not all(map(planar, WITNESSES)):
        raise ValueError("Invalid planar witness")
    orbits: Counter[str] = Counter()
    labeled: Counter[str] = Counter()
    index = 0
    for facts, count in sorted(all_cases.items()):
        if not any(matches(x, facts) for x in orders):
            kind = "inconsistent"
        else:
            if any(matches(x, facts) for x in lines):
                kind = "line"
            elif any(matches(x, facts) and usable_tie(x, facts) for x in planes):
                kind = "plane"
            else:
                raise ValueError("Uncovered case", facts)
            verify_relation(index, facts)
            for target, hard in (("individual", {0, 125}), ("Ordering", {0, 125, 185})):
                cost = 2 if index in hard else 1
                labeled[f"{target}, {cost} more"] += count
            index += 1
        orbits[kind] += 1
        labeled[kind] += count
    for kind in ("inconsistent", "line", "plane"):
        print(kind, orbits[kind], "classes,", labeled[kind], "labeled triples")
    print(index - len(REMAINING), "classes checked by a single vector equation")
    for key in sorted(labeled):
        if key not in orbits:
            print(key, labeled[key])


if __name__ == "__main__":
    main()
