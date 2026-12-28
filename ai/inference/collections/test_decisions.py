"""Run the checks with python3 -m ai.inference.collections.test_decisions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.inference.collections.decisions import (
    coefficients,
    individual,
    minimum,
    ordering,
    possible,
    simple,
)

if TYPE_CHECKING:
    from ai.inference.collections.decisions import (
        Question,
    )

A, B, C, D = range(4)
MIDPOINT = ((A, C), B, (B, (A, C)))
SECOND = ((B, D), C, (C, (B, D)))
LINE = ((0,), (1,), (2,), (3,))
SQUARE = ((0, 0), (1, 0), (0, 1), (1, 1))


def _check(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def _invalid(q: Question) -> None:
    try:
        coefficients(3, q)
    except ValueError:
        return
    raise AssertionError(f"Invalid question accepted {q}")


def test_participation() -> None:
    """Reject both missing representatives and equal contributions."""
    _invalid((A, (A, B), B))
    _invalid((A, ((C, (A, B)), ((C, A), (C, B))), B))
    _check(coefficients(3, (A, B, C)), (1, 0, -1))
    _check(coefficients(4, ((B, C), (A, C), (A, D))), (1, 0, 0, 0, 0, -1))
    _check([len(simple(i)) for i in range(3, 6)], [24, 195, 870])


def test_forcing() -> None:
    """A length ratio allows two answers. A midpoint permits just one."""
    question = (A, B, C)
    ratio = (((B, A, (A, C)), 0),)
    _check(possible(3, (), question), {-1, 0, 1})
    _check(possible(3, ratio, question), {-1, 0})
    _check(possible(3, ((MIDPOINT, 0),), question), {0})
    _check(possible(3, ((MIDPOINT, 0), (question, 1)), question), set())
    _check(possible(6, ((MIDPOINT, 0),), question), {0})
    # This tie and strict preference exercise the alternative NLSAT ordering
    # on builds of Z3 that abort on the comparison AC > AD.
    known = ((((A, B), A, (B, C)), 0), ((B, (C, D), (A, D)), -1))
    _check(possible(4, known, (C, A, D)), {-1})


def test_descriptions() -> None:
    """Keeping one prior midpoint saves one question on the line."""
    menu = (MIDPOINT, SECOND, *individual(4))
    _check(minimum(LINE, menu, ordering(4)), ((MIDPOINT, 0), (SECOND, 0)))
    _check(minimum(LINE, menu, ordering(4), (MIDPOINT,)), ((SECOND, 0),))
    _check(minimum(LINE, (), ordering(4), (MIDPOINT, SECOND)), ())
    _check(minimum(LINE, (), individual(4)), None)


def test_square() -> None:
    """The individual answers at a square leave its diagonals incomparable."""
    _check(minimum(SQUARE, (), ordering(4), individual(4)), None)
    for goal in (individual(4), ordering(4)):
        chosen = minimum(SQUARE, simple(4), goal)
        _check(len(chosen or ()), 4)


if __name__ == "__main__":
    test_participation()
    test_forcing()
    test_descriptions()
    test_square()
    print("All checks passed.")
