"""Cancel equal contributions before selecting a solver for balanced questions."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.cases import ordered
from ai.inference.experiments.algorithms.chains import Closure
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.matching import expand

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import (
        Case,
        Decision,
        Point,
        Query,
        Row,
    )
    from ai.inference.experiments.algorithms.combinations.runner import Suite


def strip_context(p: Point, x: Point, y: Point) -> Query:
    """Remove common outer members in any order. Each removal rescales both rows."""
    while isinstance(p, tuple) and isinstance(x, tuple) and isinstance(y, tuple):
        for side, member in enumerate(p):
            if member in x and member in y:
                p, x, y = p[1 - side], x[1 - x.index(member)], y[1 - y.index(member)]
                break
        else:
            break
    return p, x, y


def _reduce(row: Decision) -> Row | None:
    """Recognize an Entity comparison even when common shares are regrouped."""
    p, x, y, sign = row
    if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
        return cast("Row", row)
    # Expansion cancels common contributions. Balance guarantees equal scale
    # when only one term remains on either side.
    left, right = expand(*strip_context(p, x, y))
    if len(left) != 1 or len(right) != 1:
        return None
    a, b = next(iter(left))
    c, d = next(iter(right))
    if a in {c, d}:
        return a, b, d if a == c else c, sign
    if b in {c, d}:
        return b, a, d if b == c else c, sign
    return None


class Cancellation:
    """Use Ordering and Cuts if all premises reduce to Entity comparisons."""

    def __init__(self, facts: list[Decision], *, retain: bool = False) -> None:
        """Fall back to Linear on a miss, optionally keeping the reduced prefix."""
        rows: list[Row] = []
        self.model: Linear | Ideals
        for fact in facts:
            row = _reduce(fact)
            if row is None:
                self.model = Linear([*rows, *facts[len(rows) :]] if retain else facts)
                return
            rows.append(row)
        self.model = Ideals(Closure(rows))

    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """Strip explicit outer members before expanding the remaining terms."""
        return self.model.answer(*strip_context(subject, first, second))


def _queries(seed: int, *, common: bool) -> Case:
    case = ordered(seed, width=2, count=96)
    if common:
        context = (((30, 31), (32, 33)), ((34, 35), (36, 37)))
        case.questions = [
            ((p, context), (context, x), (y, context)) for p, x, y in case.questions
        ]
    return case


def _record(seed: int, *, miss: bool) -> Case:
    case = ordered(seed, width=2, count=25)
    # Every original Entity has share 1/4; the other three shares appear
    # in all participants, but the Collection trees group them differently.
    case.facts = [
        (((p, 30), (31, 32)), ((30, 31), (x, 32)), ((32, 30), (31, y)), sign)
        for p, x, y, sign in case.facts
    ]
    extra = case.questions.pop()
    witness = case.reference.pop()
    if miss:
        case.facts.append((*extra, next(iter(witness))))
    return case


def suites() -> dict[str, Suite]:
    """Compare the same optimization with graph and linear baselines."""
    return {
        "wrapped": (
            lambda seed: _queries(seed, common=True),
            {"Ideals": _graph, "Cancellation": _combined},
        ),
        "plain": (
            lambda seed: _queries(seed, common=False),
            {"Ideals": _graph, "Cancellation": _combined},
        ),
        "regrouped": (
            lambda seed: _record(seed, miss=False),
            {"Linear": _linear, "Cancellation": _combined},
        ),
        "late_miss": (
            lambda seed: _record(seed, miss=True),
            {
                "Linear": _linear,
                "Cancellation": _combined,
                "Retain": lambda c: Cancellation(c.facts, retain=True),
            },
        ),
    }


def _linear(case: Case) -> Linear:
    return Linear(case.facts)


def _graph(case: Case) -> Ideals:
    return Ideals(Closure(cast("list[Row]", case.facts)))


def _combined(case: Case) -> Cancellation:
    return Cancellation(case.facts)


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 27833)
