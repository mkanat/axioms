"""Check the simultaneous constructions and their infinite continuations."""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING

if TYPE_CHECKING or __package__:
    from ai.inference.collections.support import simple_growth as growth
else:
    import simple_growth as growth


def decisions(threshold: int) -> list[growth.Decision]:
    """Return all decisions through the first three terms of the recurrence."""
    if threshold == 13:
        return [
            *growth.decisions(8),
            ("CM", "KO", "AM"),
            ("AK", "LI", "CK"),
            ("CH", "LM", "AH"),
            ("CN", "MI", "AN"),
            ("AO", "NJ", "CO"),
            ("CO", "PE", "AO"),
            ("AK", "QP", "CK"),
            ("CQ", "RO", "AQ"),
            ("CR", "SN", "AR"),
            ("CT", "SQ", "AT"),
            ("CU", "TL", "AU"),
        ]
    if threshold == 17:
        return [
            *growth.decisions(5)[:4],
            ("AI", "MH", "CI"),
            ("CI", "JF", "AI"),
            ("CJ", "KB", "AJ"),
            ("CL", "HK", "AL"),
            ("AG", "IL", "CG"),
            ("CN", "KG", "AN"),
            ("CO", "MN", "AO"),
            ("CP", "IO", "AP"),
            ("CK", "PQ", "AK"),
            ("CR", "KO", "AR"),
            ("AM", "RS", "CM"),
            ("CN", "SE", "AN"),
            ("CQ", "HF", "AQ"),
            ("CQ", "TR", "AQ"),
            ("AU", "TG", "CU"),
            ("AV", "US", "CV"),
        ]
    raise ValueError("Unknown construction")


type Bounds = tuple[int, int, list[tuple[str, int, int]]]


def check(
    threshold: int,
    order: str,
    expected: list[str],
    bounds: Bounds,
) -> None:
    """Verify the decisions, two planar drawings and the recurrence bounds."""
    rules = decisions(threshold)
    names = growth.LABELS[: len(order) + 8]
    if len(rules) + 2 != len(order) or len(names) != len(order) + 8:
        raise ValueError("Incorrect number of labels")
    for i in range(len(order), len(names)):
        z = names[i]
        rules.append(("C" + z, names[i - 1] + names[i - 3], "A" + z))
    solution = growth.solve(rules)
    points: dict[str, growth.Row] = dict(zip(names, solution, strict=True))

    def position(a: str) -> int:
        return 2 * points[a][0] + points[a][1]

    if "".join(sorted(names, key=position)) != order + names[len(order) :]:
        raise ValueError("Incorrect order")
    if growth.unresolved(solution) != expected:
        raise ValueError("Unexpected open questions")

    signs = []
    for height, u, v in ((5, 8, 0), (-30, 0, 8)):
        x = (14, 9, -8, -8, -8, 0, 0, 0, u if threshold == 13 else 0)
        y = (height, 0, -4, -4, -4, 0, 0, 0, v if threshold == 13 else 0)
        signs.append(growth.example_differences(solution, rules, expected, x, y))
    if any(a * b >= 0 for a, b in zip(*signs, strict=True)):
        raise ValueError("The drawings did not reverse every open answer")

    check_tail(points, order, bounds)
    print(f"Checked through {len(rules)} decisions and verified the tail bounds.")
    print(*expected)
    for row in signs:
        print(*row)


def check_tail(points: dict[str, growth.Row], order: str, data: Bounds) -> None:
    """Verify the ball and projection bounds at the start of the recurrence."""
    minimum, denominator, bounds = data
    sub, times = growth.subtract, growth.scaled
    ref = times(points[order[0]], -1)
    if (
        ref[0] <= 0
        or 3 * ref[0] + 2 * ref[1] - 2 * sum(map(abs, ref[2:])) < 2 * minimum
    ):
        raise ValueError("Incorrect lower bound on the reference norm")
    if "".join(name for name, _, _ in bounds) != order[-3:]:
        raise ValueError("Wrong initial terms of the recurrence")
    for name, scale, bound in bounds:
        err = sub(times(points[name], denominator), times(ref, scale))
        if err[0] or sum(map(abs, err)) > bound:
            raise ValueError("Incorrect error bound")
        if 2 * scale < 3 * denominator or bound + denominator > 5 * scale:
            raise ValueError("Incorrect ball bound")
        y = (*points[name], 1)
        for a, b in pairwise(order):
            d = (*sub(points[b], points[a]), 0)
            plus, minus = sub(y, times(d, -1)), sub(y, d)
            if minus[0] < 0:
                minus = times(minus, -1)
            if plus <= minus or not growth.dominates(plus, minus):
                raise ValueError(f"Unverified projection of {name} on {a}{b}")


def check_finite() -> None:
    """Verify the separate examples for fifteen and sixteen decisions."""
    first = growth.decisions(5)[:4]
    fifteen = [
        *first,
        ("AH", "KG", "CH"),
        ("CJ", "GI", "AJ"),
        ("CI", "NO", "AI"),
        ("CO", "GF", "AO"),
        ("CM", "KL", "AM"),
        ("AK", "PQ", "CK"),
        ("AP", "IM", "CP"),
        ("CL", "QE", "AL"),
        ("CN", "MF", "AN"),
        ("CQ", "JH", "AQ"),
        ("CH", "IF", "AH"),
    ]
    sixteen = [
        *first,
        ("AH", "LG", "CH"),
        ("CH", "IF", "AH"),
        ("CI", "JB", "AI"),
        ("CJ", "OP", "AJ"),
        ("CK", "GJ", "AK"),
        ("CN", "LM", "AN"),
        ("AL", "QR", "CL"),
        ("CQ", "JN", "AQ"),
        ("CM", "RE", "AM"),
        ("CP", "GF", "AP"),
        ("CR", "KH", "AR"),
        ("CO", "NF", "AO"),
    ]
    expected = ["CAB", "CBD", "ABD", "CDE", "ADE", "CEF", "AEF"]
    for rules in (fifteen, sixteen):
        solution = growth.solve(rules)
        if growth.unresolved(solution) != expected:
            raise ValueError("Unexpected open questions in the finite examples")
        signs = [
            growth.example_differences(
                solution, rules, expected, (14, 9, -8, -8, -8), (height, 0, -4, -4, -4)
            )
            for height in (5, -30)
        ]
        if any(a * b >= 0 for a, b in zip(*signs, strict=True)):
            raise ValueError("Expected opposite preferences on all seven questions")
        print(f"Checked {len(rules)} decisions.")
        print(*expected)
        for row in signs:
            print(*row)


def main() -> None:
    """Certify the open questions and the continuations."""
    check(
        13,
        "PONMJIHGCABDEFKLQRSTU",
        ["CAB", "CBD", "ABD", "CDE", "ADE", "CEF", "AEF", "CGJ", "AGJ"],
        (76, 43, [("S", 134, 443), ("T", 192, 660), ("U", 214, 786)]),
    )
    check_finite()
    check(
        17,
        "RPMOKJICABDEFSNGLHQTUV",
        ["CAB", "CBD", "ABD", "CDE", "ADE", "CEF", "AEF"],
        (99, 262, [("T", 459, 1766), ("U", 545, 2312), ("V", 571, 2542)]),
    )


if __name__ == "__main__":
    main()
