"""Integer and rational checks for simple_growth.md and extend_optimum.md."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, pairwise
from math import isqrt

type Row = tuple[int, ...]
type Decision = tuple[str, str, str]

LABELS = "CABDEFGHIJKLMNOPQRSTUVWXYZabcd"
FIRST = ("AA", "BC", "AB")
BRIDGE = ("IJ", "MN", "HK")
DOUBLE_ERROR = {BRIDGE, ("AD", "HI", "BB")}


def decisions(k: int) -> list[Decision]:
    """Each triple gives the judge, favored participant and other participant."""
    if not 5 <= k <= 24:
        raise ValueError("The finite check covers five through twenty-four decisions")
    rules = [FIRST, ("CD", "BB", "AD"), ("CE", "DD", "AE")]
    if k not in {6, 7}:
        rules.append(("CF", "EE", "AF"))
    if k == 5:
        return [*rules, ("AG", "EF", "CG")]
    if k <= 8:
        gaps = {6: "EE", 7: "EEE", 8: "EFE"}[k]
        left = "GHIJ" if k == 8 else "FGHI"
        for i, label in enumerate(gaps):
            rules.append(("C" + left[i], label + left[i + 1], "A" + left[i]))
        last = left[len(gaps)]
        return [*rules, ("C" + last, left[0] * 2, "A" + last)]

    rules.extend(
        [
            ("AF", "HG", "CF"),
            ("CI", "HE", "AI"),
            ("CJ", "IF", "AJ"),
            ("CK", "JE", "AK"),
            ("CH", "GK", "AH"),
            ("AG", "LJ", "CG"),
            ("CL", "MK", "AL"),
            BRIDGE,
            ("CN", "OM", "AN"),
            ("CP", "OF", "AP"),
            ("CQ", "PN", "AQ"),
            ("CR", "QH", "AR"),
        ]
    )
    for i in range(LABELS.index("R"), k + 1):
        z = LABELS[i + 1]
        rules.append(("C" + z, LABELS[i] + LABELS[i - 2], "A" + z))
    return rules[:k]


def arm(p: str, q: str, points: dict[str, Row]) -> Row:
    """Twice the vector between two participant marks."""
    return tuple(
        a + b - c - d
        for a, b, c, d in zip(
            points[p[0]], points[p[1]], points[q[0]], points[q[1]], strict=True
        )
    )


def solve(rules: list[Decision]) -> list[Row]:
    """Express all positions in v_0, e and the errors by elimination."""
    k = len(rules)
    if rules[0] != FIRST:
        raise ValueError("Incorrect list of decisions")
    variables = LABELS[3 : k + 2]
    offset = len(variables)
    width = k + 1
    equations: list[list[int]] = []
    for i, (p, q, r) in enumerate(rules[1:]):
        if (
            len({p, q, r}) != 3
            or len(set(p + q + r)) < 3
            or not set(p + q + r) <= set(LABELS[: k + 2])
        ):
            raise ValueError("Invalid participants")
        # Twice the displacement from q to p is one new bounded error.
        row = [p.count(x) - q.count(x) for x in variables]
        row.extend([q.count(x) - p.count(x) for x in "BA"])
        row.extend([0] * offset)
        row[offset + 2 + i] = 2 if (p, q, r) in DOUBLE_ERROR else 1
        equations.append(row)

    # All these systems admit unit pivots. Fail if any pivot is missing.
    for col in range(len(variables)):
        index = next(
            i for i in range(col, len(equations)) if abs(equations[i][col]) == 1
        )
        equations[col], equations[index] = equations[index], equations[col]
        pivot = equations[col]
        if pivot[col] < 0:
            pivot[:] = [-v for v in pivot]
        for i, row in enumerate(equations):
            if i != col and (factor := row[col]):
                row[:] = [v - factor * u for v, u in zip(row, pivot, strict=True)]
    zero = (0,) * width
    result: list[Row] = [zero, (0, 1, *zero[2:]), (1, *zero[1:])]
    result.extend(tuple(r[offset:]) for r in equations)
    verify_solution(rules, result)
    return result


def construct(k: int) -> list[Row]:
    """Build the construction for the indicated number of decisions."""
    rules = decisions(k)
    if len(rules) != k:
        raise ValueError("Incorrect number of decisions")
    return solve(rules)


def verify_solution(rules: list[Decision], result: list[Row]) -> None:
    """Check each arm and exhibit a consistent drawing with distinct labels."""
    k = len(rules)
    points: dict[str, Row] = dict(zip(LABELS[: k + 2], result, strict=True))
    width = k + 1
    for i, (p, q, r) in enumerate(rules[1:]):
        bound = 2 if (p, q, r) in DOUBLE_ERROR else 1
        long_arm = arm(p, r, points)
        short_arm = arm(p, q, points)
        if long_arm[0] or any(long_arm[i + 2 :]) or sum(map(abs, long_arm)) > bound:
            raise ValueError("Incorrect error bound")
        if short_arm != tuple(bound * int(j == i + 2) for j in range(width)):
            raise ValueError("Incorrect solution")

    # A witness on a line in half units. For the extra decision IJ about
    # MN and HK make I-H differ from K-J, so the farther mark is distinct.
    bridge = BRIDGE in rules

    def witness(x: Row) -> int:
        return 4 * x[0] + 2 * x[1] + (x[6] if bridge else 0)

    if len({witness(p) for p in result}) != k + 2:
        raise ValueError("Coincident labels")
    for p, q, r in rules:
        if abs(witness(arm(p, q, points))) >= abs(witness(arm(p, r, points))):
            raise ValueError("False answer in witness")


def subtract(x: Row, y: Row) -> Row:
    """Difference in the coordinates v_0, e, h_0, h_1, ..."""
    return tuple(a - b for a, b in zip(x, y, strict=True))


def scaled(x: Row, coefficient: int) -> Row:
    """Integer multiple of a row."""
    return tuple(coefficient * a for a in x)


def dominates(x: Row, y: Row) -> bool:
    """Certify that x has greater length when x[0] >= y[0] >= 0."""
    r, s = x[0], y[0]
    if r == s:
        return (
            r > 0
            and x[1] > y[1]
            and x[2:] == y[2:]
            and 3 * r + x[1] + y[1] >= 2 * sum(map(abs, x[2:]))
        )

    c = subtract(scaled(x, r), scaled(y, s))
    d = subtract(scaled(y, r), scaled(x, s))
    limit = 3 * (r * r - s * s) + 2 * c[1]
    if limit >= 2 * (sum(map(abs, c[2:])) + sum(map(abs, d[1:]))):
        return True
    # Try q = 0 and 1 first. The later constructions also use interior points.
    for eight_q in (0, 8, 7, 6):
        intercept = Fraction(0)
        slope = Fraction(2 * d[1])
        for a, b in zip(c[2:], d[2:], strict=True):
            if a == b == 0:
                continue
            weight = Fraction(
                isqrt(2500 * (4 * (a * a + b * b) - eight_q * a * b)), 100
            )
            if weight == 0:
                break
            intercept += weight + (a * a + b * b) / weight
            slope -= 2 * a * b / weight
        else:
            if intercept + abs(slope) <= limit:
                return True
    return False


def unresolved(points: list[Row]) -> list[str]:
    """Return unverified questions, with the judge in the middle."""
    result: list[str] = []
    for judge, center in enumerate(points):
        arms = {}
        for i, point in enumerate(points):
            if i != judge:
                arm = subtract(point, center)
                arms[i] = scaled(arm, -1) if arm[0] < 0 else arm
        for i, j in combinations(arms, 2):
            x, y = arms[i], arms[j]
            if not dominates(max(x, y), min(x, y)):
                result.append(LABELS[i] + LABELS[judge] + LABELS[j])
    return result


def example_differences(
    points: list[Row], rules: list[Decision], questions: list[str], x: Row, y: Row
) -> list[int]:
    """Check a planar realization and evaluate YZ squared minus XY squared."""

    # Give the components of B, A and the first errors. All remaining
    # errors vanish. Only the height of B will vary in either example.
    def evaluate(row: Row, direction: Row) -> int:
        return sum(a * b for a, b in zip(row[: len(direction)], direction, strict=True))

    drawing: dict[str, Row] = {
        name: (evaluate(row, x), evaluate(row, y))
        for name, row in zip(LABELS[: len(points)], points, strict=True)
    }
    if len({point[0] for point in drawing.values()}) != len(points):
        raise ValueError("Repeated horizontal coordinates")

    def distance(p: str, q: str) -> int:
        return sum(t * t for t in arm(p, q, drawing))

    if any(distance(p, q) >= distance(p, r) for p, q, r in rules):
        raise ValueError("Incorrect decision in a planar example")
    return [
        (distance(b + b, c + c) - distance(b + b, a + a)) // 4 for a, b, c in questions
    ]


def verify_open(points: list[Row], questions: list[str]) -> None:
    """Two planar drawings agree on every decision but reverse all ten answers."""
    rules = decisions(len(points) - 2)
    x = (14, 9, -8, -8, -8, -6, 8)
    first, second = [
        example_differences(points, rules, questions, x, (t, 0, -4, -4, -4, -6, 4))
        for t in (5, -30)
    ]
    if first != [-31, -184, -13, -288, -9, -496, -1, 2453, 197, -4485]:
        raise ValueError("Incorrect first drawing")
    if second != [844, 96, 267, 272, 551, 624, 1119, -347, -211483, 2235]:
        raise ValueError("Incorrect second drawing")
    if any(a * b >= 0 for a, b in zip(first, second, strict=True)):
        raise ValueError("Expected opposite signs for every remaining question")


def verify_extension(points: list[Row], *, sequential: bool = False) -> None:
    """Verify the hypotheses for repeating the same rule in either sequence."""
    x: dict[str, Row] = dict(zip(LABELS[: len(points)], points, strict=True))
    reference = x["F"]
    if sequential:
        order = "LKHGFEDBACIJMNOPQRST"
        # Use the reflected and translated positions A - X.
        x = {label: subtract(x["A"], row) for label, row in x.items()}
        bounds = [("L", -39, 55), ("R", 257, 413), ("S", 406, 654), ("T", 644, 1040)]
    else:
        order = "MLGCABDEFHIJKNOPQR"
        bounds = [("M", -46, 106), ("P", 128, 300), ("Q", 206, 490), ("R", 218, 522)]

    def position(n: str) -> int:
        return 4 * x[n][0] + 2 * x[n][1] + (0 if sequential else x[n][6])

    if list(order) != sorted(LABELS[: len(order)], key=position):
        raise ValueError("Incorrect order")
    if len(x) != len(order) + 8:
        raise ValueError("Expected the finite check through index ten")
    for i in range(len(order), len(x)):
        gap = subtract(x[LABELS[i]], x[LABELS[i - 1]])
        error = subtract(gap, x[LABELS[i - 3]])
        if abs(error[i - 1]) != 1 or sum(map(abs, error)) != 1:
            raise ValueError("Incorrect recurrence")
    for name in order[-3:]:
        y = x[name] + (1,)
        for a, b in pairwise(order):
            gap = (*subtract(x[b], x[a]), 0)
            plus = subtract(y, scaled(gap, -1))
            minus = subtract(y, gap)
            if minus[0] < 0:
                minus = scaled(minus, -1)
            if not dominates(plus, minus):
                raise ValueError(f"Unverified projection of {name} along {a}{b}")
    for name, four_times_multiplier, bound in bounds:
        error = subtract(scaled(x[name], 4), scaled(reference, four_times_multiplier))
        if error[0] or sum(map(abs, error)) > bound:
            raise ValueError("Incorrect length bound")


def main() -> None:
    """Check the specified constructions, with no search."""
    for k in range(5, 25):
        points = construct(k)
        misses = unresolved(points)
        print(k, len(misses), *misses)
        expected = {5: 8, 6: 8, 7: 9, 8: 9}.get(k, 10)
        if len(misses) != expected:
            raise ValueError("Unexpected number of unsettled comparisons")
        if k >= 9 and " ".join(misses) != "CAB CBD ABD CDE ADE CEF AEF GEH GFI FHK":
            raise ValueError("Unexpected set of open questions")
        if k == 24:
            verify_open(points, misses)
            verify_extension(points)
    # Keep the eight earlier answers and add just one Entity.
    extended = solve([*decisions(8), ("CK", "II", "AK")])
    if " ".join(unresolved(extended)) != "CAB CBD ABD CDE ADE CEF AEF CGJ AGJ CIK AIK":
        raise ValueError("Unexpected extension of the eight-decision example")


if __name__ == "__main__":
    main()
