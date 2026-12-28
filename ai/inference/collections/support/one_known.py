"""Check the single simple prior in one_known.md using integer arithmetic."""

from __future__ import annotations

from itertools import combinations, permutations
from typing import TYPE_CHECKING

from ai.inference.collections.decisions import coefficients, simple

if TYPE_CHECKING:
    from ai.inference.collections.decisions import Participant, Row

A, B, C, D, E, F = range(6)
LINES: tuple[tuple[Participant, Row, Row], ...] = (
    (A, (1, 2, 0, 2), (0, 1, 0, 2)),
    ((A, C), (0, 11, 10, 0), (0, 11, 10, 2)),
    (E, (1, 4, 0, 4, 2), (0, 2, 0, 4, 0)),
    ((A, E), (0, 24, 7, 16, 23), (0, 24, 7, 18, 23)),
    ((C, E), (0, 24, 7, 16, 16), (0, 24, 7, 18, 16)),
    ((E, F), (0, 24, 7, 16, -25, 48), (0, 24, 7, 18, -25, 48)),
)


def support(p: Participant) -> set[Participant]:
    """List the labels in one simple participant."""
    return {p} if isinstance(p, int) else set(p)


def check_lines(r: Participant, x: Row, y: Row) -> None:
    """Check the two line generators listed for a third participant."""

    def arms(v: Row) -> tuple[int, int]:
        if isinstance(r, int):
            mark = 2 * v[r]
        else:
            i, j = r
            if not isinstance(i, int) or not isinstance(j, int):
                raise TypeError("Expected a simple pair")
            mark = v[i] + v[j]
        return v[A] + v[B] - v[C] - v[D], v[A] + v[B] - mark

    a, b = arms(x)
    c, d = arms(y)
    if not (a == b > 0 and -c == d > 0):
        raise ValueError("Incorrect factors", r)
    for i, j in combinations(range(len(x)), 2):
        dx, dy = x[i] - x[j], y[i] - y[j]
        if dx * dy < 0 or dx == dy == 0:
            raise ValueError("Order conflict or common collision", r, i, j)
    for i, j, k in permutations(range(len(x)), 3):
        s = abs(x[i] - x[j]) - abs(x[k] - x[j])
        t = abs(y[i] - y[j]) - abs(y[k] - y[j])
        lost_on_x = not s and t and len(set(x)) == len(x)
        lost_on_y = not t and s and len(set(y)) == len(y)
        if s * t < 0 or lost_on_x or lost_on_y:
            raise ValueError("Individual comparison conflict", r, i, j, k)


def savings(
    judge: Participant, left: Participant, right: Participant, sign: int
) -> tuple[bool, bool]:
    """Decide whether a given answer saves a question for each target."""
    p, q, r = map(support, (judge, left, right))
    together = sign == 0 and len(p | q | r) == len(p) + len(q) + len(r) >= 5

    def active(favored: set[Participant], third: set[Participant]) -> bool:
        return len(p) == len(favored) == 2 and not p & favored and not third < favored

    return (
        together or (sign <= 0 and active(q, r)) or (sign >= 0 and active(r, q)),
        together,
    )


def count(n: int) -> None:
    """Compare the two rules on all distinct tests up to sign and scale."""
    participants: list[Participant] = list(range(n))
    participants.extend(combinations(range(n), 2))
    answers: dict[tuple[Row, int], tuple[bool, bool]] = {}
    for p in participants:
        for q, r in combinations(participants, 2):
            if p in {q, r} or len(support(p) | support(q) | support(r)) < 3:
                continue
            f = coefficients(n, (q, p, r))
            for sign in (-1, 0, 1):
                key = max((f, sign), (tuple(-v for v in f), -sign))
                outcome = savings(p, q, r, sign)
                if answers.setdefault(key, outcome) != outcome:
                    raise ValueError("Equivalent questions disagree", key)
    if len(answers) != 3 * len(simple(n)):
        raise ValueError("Incomplete enumeration")
    counts = tuple(map(sum, zip(*answers.values(), strict=True)))
    print(n, len(answers), *counts)


if __name__ == "__main__":
    for participant, first, second in LINES:
        check_lines(participant, first, second)
    print("Entities, possible starts, save one for individuals, save one for Ordering")
    for n in range(3, 7):
        count(n)
