"""Combine common-context cancellation, both directions of Agreement, and Linear."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations import agreement, cancellation
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.linear import Linear

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite


class Simplified:
    """Cancel shared outer members before either branch of a balanced solver."""

    def __init__(self, facts: list[Decision], *, propagate: bool) -> None:
        """Retain the simplified questions on a miss, too."""
        reduced = [(*cancellation.strip_context(p, x, y), v) for p, x, y, v in facts]
        self.model = agreement.Agreement(reduced) if propagate else Linear(reduced)

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Use only on these problems whose reduced questions satisfy Participation."""
        return self.model.answer(*cancellation.strip_context(p, x, y))


def wrapped(seed: int, hits: int) -> Case:
    """Give every comparison a separate fresh common member in all three places."""
    case = agreement.generate(seed, hits=hits)

    def wrap(p: Point, x: Point, y: Point, t: int) -> Query:
        return ((p, t), (t, x), (y, t))

    facts = [(*wrap(p, x, y, i), v) for i, (p, x, y, v) in enumerate(case.facts, 200)]
    questions = [wrap(p, x, y, i) for i, (p, x, y) in enumerate(case.questions, 500)]
    return Case(facts, questions, case.reference, complete=True)


def suites() -> dict[str, Suite]:
    """Compare the two shortcuts in isolation and together."""

    def cohort(hits: int) -> Suite:
        return (
            lambda seed: wrapped(seed, hits),
            {
                "Linear": lambda c: Linear(c.facts),
                "Agreement": lambda c: agreement.Agreement(c.facts),
                "Cancel": lambda c: Simplified(c.facts, propagate=False),
                "Together": lambda c: Simplified(c.facts, propagate=True),
            },
        )

    return {"all": cohort(48), "half": cohort(24), "none": cohort(0)}


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 27836)
