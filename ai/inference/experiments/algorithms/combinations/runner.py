"""Run a randomized paired comparison of complete answer sets with fresh indexes."""

from __future__ import annotations

import csv
import gc
import os
from itertools import starmap
from pathlib import Path
from random import Random
from time import perf_counter_ns
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.benchmark import Suite

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup
    from ai.inference.experiments.algorithms.cases import Case

__all__ = ["Suite", "run"]

BLOCKS = 48
BUDGET_MS = 250


def _trial(
    case: Case, methods: dict[str, Setup], rng: Random
) -> list[tuple[str, int, int, int, str]]:
    expected = case.reference
    complete = case.complete
    results = []
    for order, method in enumerate(rng.sample(list(methods), len(methods))):
        setup = methods[method]
        gc.collect()
        start = perf_counter_ns()
        model = setup(case)
        built = perf_counter_ns()
        answers: list[frozenset[int]]
        try:
            answers = list(starmap(model.answer, case.questions))
        except TimeoutError:
            if len(case.questions) != 1:
                raise
            answers = []
        end = perf_counter_ns()
        del model
        if answers:
            for q, answer, ref in zip(case.questions, answers, expected, strict=True):
                if (
                    not answer
                    or not answer <= {-1, 0, 1}
                    or not ref <= answer
                    or (complete and answer != ref)
                ):
                    raise ValueError((method, q, answer, ref))
            expected = answers
            complete = True
        # One three-bit mask per question. Empty denotes a timeout.
        masks = "".join(str(sum(1 << (x + 1) for x in ans)) for ans in answers)
        results.append((method, order, built - start, end - built, masks))
    return results


def run(suites: dict[str, Suite], output: Path, seed: int) -> None:
    """Discard the warm-up and record 48 blocks in random order."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    if folder := os.environ.get("INFERENCE_RESULTS"):
        output = Path(folder) / output.name
    with output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "suite",
                "block",
                "seed",
                "facts",
                "queries",
                "method",
                "order",
                "setup_ns",
                "query_ns",
                "masks",
            ]
        )
        for k in range(-1, BLOCKS):
            for suite in rng.sample(list(suites), len(suites)):
                generate, methods = suites[suite]
                case_seed = rng.getrandbits(60)
                case = generate(case_seed)
                for row in _trial(case, methods, rng):
                    if k >= 0:
                        writer.writerow(
                            (
                                suite,
                                k,
                                case_seed,
                                len(case.facts),
                                len(case.questions),
                                *row,
                            )
                        )
            f.flush()
