"""Check the nine exceptions from sixteen decisions onward, in exact arithmetic."""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING

if TYPE_CHECKING or __package__:
    from ai.inference.collections.support import simple_growth as growth
else:
    import simple_growth as growth

ORDER = "RQPONMLKFEDBACGHIJSTUV"
OPEN = ["CAB", "CBD", "ABD", "CDE", "ADE", "CEF", "AEF", "CGJ", "AGJ"]


def decisions() -> list[growth.Decision]:
    """Give the first twenty decisions and repeat the last rule through x_10."""
    rules = [
        *growth.decisions(8),
        ("AK", "LJ", "CK"),
        ("CM", "LF", "AM"),
        ("CN", "KM", "AN"),
        ("CP", "NL", "AP"),
        ("AP", "QJ", "CP"),
        ("CQ", "RI", "AQ"),
        ("AR", "OK", "CR"),
        ("CP", "OF", "AP"),
        ("CH", "SR", "AH"),
        ("CS", "TM", "AS"),
        ("CS", "UO", "AS"),
        ("CS", "VQ", "AS"),
    ]
    labels = growth.LABELS
    for i in range(len(ORDER), len(ORDER) + 8):
        z = labels[i]
        rules.append(("C" + z, labels[i - 1] + labels[i - 3], "A" + z))
    return rules


def main() -> None:
    """Verify the initial decisions, both examples and the recurrence bounds."""
    rules = decisions()
    solution = growth.solve(rules)
    names = growth.LABELS[: len(rules) + 2]
    points: dict[str, growth.Row] = dict(zip(names, solution, strict=True))
    sub, times = growth.subtract, growth.scaled

    def position(a: str) -> int:
        return 2 * points[a][0] + points[a][1]

    if (
        "".join(sorted(names, key=position, reverse=True))
        != ORDER + names[len(ORDER) :]
    ):
        raise ValueError("Incorrect order")
    if growth.unresolved(solution) != OPEN:
        raise ValueError("Unexpected open questions")

    signs = []
    for height, u, v in ((5, 8, 0), (-30, 0, 8)):
        x = (14, 9, -8, -8, -8, 0, 0, 0, u)
        y = (height, 0, -4, -4, -4, 0, 0, 0, v)
        signs.append(growth.example_differences(solution, rules, OPEN, x, y))
    if any(a * b >= 0 for a, b in zip(*signs, strict=True)):
        raise ValueError("The two drawings did not reverse all nine answers")

    ref = points["R"]
    if 3 * ref[0] + 2 * ref[1] - 2 * sum(map(abs, ref[2:])) < 304:
        raise ValueError("Incorrect lower bound on the reference norm")
    for name, scale, bound in (("T", 58, 286), ("U", 78, 300), ("V", 83, 232)):
        err = sub(times(points[name], -42), times(ref, scale))
        if err[0] or sum(map(abs, err)) > bound or bound + 42 > 6 * scale:
            raise ValueError("Incorrect ball bound")
        y = (*times(points[name], -1), 1)
        for a, b in pairwise(ORDER):
            d = (*sub(points[a], points[b]), 0)
            plus, minus = sub(y, times(d, -1)), sub(y, d)
            if minus[0] < 0:
                minus = times(minus, -1)
            if plus <= minus or not growth.dominates(plus, minus):
                raise ValueError(f"Unverified projection of {name} on {a}{b}")
    print("Checked through 28 decisions and verified the tail bounds.")
    print(*OPEN)
    for row in signs:
        print(*row)


if __name__ == "__main__":
    main()
