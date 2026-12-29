"""Check the index choice for Two-Member Matching on long comparison chains."""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded experiment.

from __future__ import annotations

from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.cases import Case, ordered
from ai.inference.experiments.algorithms.chains import Closure
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.combinations.word_pairs import Pairs
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.matching import Matching

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Query, Row
    from ai.inference.experiments.algorithms.combinations.runner import Suite


def generate(seed: int, count: int) -> Case:
    """Ask random disjoint pair questions on the original 96-Entity graph."""
    rng = Random(seed)
    case = ordered(rng.getrandbits(60), count=0)
    questions: list[Query] = []
    for _ in range(count):
        p, q, a, b = rng.sample(range(96), 4)
        questions.append(((p, q), a, b))
    return Case(case.facts, questions, [frozenset()] * count)


def suite(count: int) -> Suite:
    """Compare two indexes and two alternative solvers including all setup."""
    return (
        lambda seed: generate(seed, count),
        {
            "Ideals": lambda c: Ideals(Closure(cast("list[Row]", c.facts))),
            "Matching": lambda c: Matching(Closure(cast("list[Row]", c.facts))),
            "Cross": lambda c: Pairs(cast("list[Row]", c.facts), cross=True),
            "Indexed": lambda c: Pairs(
                cast("list[Row]", c.facts), cross=True, closure=True
            ),
        },
    )


if __name__ == "__main__":
    run(
        {"one": suite(1), "batch": suite(128)},
        Path(__file__).with_suffix(".csv"),
        27838,
    )
