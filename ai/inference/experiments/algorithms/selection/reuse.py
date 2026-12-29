"""Ask successive fresh mixed batches about a single unchanged word record.

The initial setup sees the total number of questions. A selector keeps its
index for the entire run. Both forced choices use the same query dispatch.
"""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded samples.

from __future__ import annotations

import sys
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.selection import words
from ai.inference.experiments.algorithms.selection.dispatch import select

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.inference.experiments.algorithms.benchmark import Setup, Suite
    from ai.inference.experiments.algorithms.cases import Case, Row

SEED = 94728319


def combine(generate: Callable[[int], Case], seed: int, batches: int) -> Case:
    """Concatenate independent samples drawn from the same corpus."""
    rng = Random(seed)
    result = generate(rng.getrandbits(60))
    for _ in range(1, batches):
        batch = generate(rng.getrandbits(60))
        if batch.facts != result.facts or batch.complete != result.complete:
            raise ValueError("Batches must use the same record and reference type")
        result.questions.extend(batch.questions)
        result.reference.extend(batch.reference)
    return result


def suites(rows: list[Row]) -> dict[str, Suite]:
    """Vary the total question count while preserving the mix of shapes."""
    make = words.suites(rows)["words_mix"][0]
    methods: dict[str, Setup] = {
        "Select": select,
        "SearchOnly": lambda case: select(case, index="search"),
        "ClosureOnly": lambda case: select(case, index="closure"),
    }

    def cohort(count: int) -> Suite:
        return (lambda seed: combine(make, seed, count)), methods

    return {
        "reuse_one": cohort(1),
        "reuse_three": cohort(3),
        "reuse_six": cohort(6),
    }


if __name__ == "__main__":
    run(
        suites(cases.words(Path(sys.argv[1]))), Path(__file__).with_suffix(".csv"), SEED
    )
