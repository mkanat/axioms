"""Switch indexes on the first expensive question, even late in a short batch.

The choice of index affects cost only. Both indexes represent the same record
and every trial pays for constructing both if the switch happens after setup.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded trials.
from __future__ import annotations

from functools import partial
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast, override

from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.matching import Matching
from ai.inference.experiments.algorithms.selection.batches import generate
from ai.inference.experiments.algorithms.selection.dispatch import (
    Selector,
    _dense,  # ruff: ignore[import-private-name]  # Preserve the frozen threshold.
    _nested,  # ruff: ignore[import-private-name]  # Preserve the frozen shape test.
    select,
)
from ai.inference.experiments.algorithms.selection.graph import Graph

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Model, Setup, Suite
    from ai.inference.experiments.algorithms.cases import Case, Decision, Point, Row

SEED = 670129


class Promote(Selector):
    """Retain the first dense graph's search index only until nesting appears."""

    def __init__(
        self, facts: list[Decision], count: int, *, timeout_ms: int = 250
    ) -> None:
        """With six or more queries Adaptive already checks density on the first."""
        super().__init__(facts, count, adaptive=True, timeout_ms=timeout_ms)
        self._watch = self._individual and count < 6

    @staticmethod
    def wide(p: Point, x: Point, y: Point) -> bool:
        """Check if the query warrants testing graph density."""
        return _nested(p) or _nested(x) or _nested(y)

    @override
    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Check density at most once, then use the chosen index for the rest."""
        if self._watch and self.wide(p, x, y):
            self._watch = False
            if _dense(self._facts):
                self._graph = Graph(self._facts, self._count, "closure")
            elif self._graph is None:
                self._graph = Graph(self._facts, self._count, "search")
            self._defer = False
        return super().answer(p, x, y)


class Broader(Promote):
    """Also promote when one Entity compares two disjoint pairs."""

    @staticmethod
    @override
    def wide(p: Point, x: Point, y: Point) -> bool:
        """Include two disjoint alternatives even without nesting."""
        return Promote.wide(p, x, y) or (
            isinstance(p, int)
            and isinstance(x, tuple)
            and isinstance(y, tuple)
            and x[0] not in y
            and x[1] not in y
        )


def compact(seed: int, *, count: int) -> Case:
    """Insert one question comparing two pairs after ordinary Entity questions."""
    rng = Random(seed)
    case = generate(rng.getrandbits(60), n=64, count=count, kind="entity")
    p, a, b, c, d = rng.sample(range(64), 5)
    case.questions[-1] = p, (a, b), (c, d)
    # Compare complete results to both cuts and matching for this question.
    case.reference[-1] = frozenset()
    case.complete = False
    return case


def _rows(case: Case) -> list[Row]:
    return cast("list[Row]", case.facts)


def suites() -> dict[str, Suite]:
    """Repeat with fresh seeds. Controls measure monitoring and unnecessary setup."""
    policies: dict[str, Setup] = {
        "Adaptive": partial(select, adaptive=True),
        "Promote": lambda c: Promote(c.facts, len(c.questions)),
        "Broader": lambda c: Broader(c.facts, len(c.questions)),
    }
    individual: dict[str, Setup] = {
        **policies,
        "Search": lambda c: cast("Model", Search(_rows(c))),
        "Closure": lambda c: cast("Model", Closure(_rows(c))),
    }
    general: dict[str, Setup] = {
        **policies,
        "Ideals": lambda c: Ideals(Closure(_rows(c))),
        "Matching": lambda c: Matching(Closure(_rows(c))),
    }
    sparse: dict[str, Setup] = {
        **general,
        "MatchingSearch": lambda c: Matching(Search(_rows(c))),
    }
    return {
        "shuffled": (partial(generate, n=48, count=4, kind="mixed"), general),
        "larger": (partial(generate, n=72, count=4, kind="mixed"), general),
        "wide_first": (partial(generate, n=64, count=1, kind="nested"), general),
        "sparse_short": (
            partial(generate, n=128, count=4, kind="mixed", stride=20),
            sparse,
        ),
        "sparse_long": (
            partial(generate, n=128, count=48, kind="mixed", stride=20),
            sparse,
        ),
        "individual_short": (
            partial(generate, n=64, count=4, kind="entity"),
            individual,
        ),
        "individual_long": (
            partial(generate, n=64, count=96, kind="entity"),
            individual,
        ),
        "compact_one": (partial(compact, count=1), general),
        "compact_late": (partial(compact, count=4), general),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), SEED)
