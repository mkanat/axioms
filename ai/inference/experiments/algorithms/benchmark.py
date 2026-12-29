"""Paired benchmarks. Each trial starts with fresh indexes and the same questions."""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Deterministic trials.
from __future__ import annotations

import argparse
import csv
import gc
from collections import Counter
from collections.abc import Callable
from itertools import starmap
from pathlib import Path
from random import Random
from time import perf_counter_ns
from typing import TYPE_CHECKING, Protocol, cast

from ai.inference.experiments.algorithms.cases import (
    Case,
    holdout,
    implications,
    implied,
    mixed,
    ordered,
    unstructured,
    words,
)
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.geometry import Euclidean, Hybrid
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.matching import Matching

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.experiments.algorithms.cases import (
        Point,
        Row,
    )

BUDGET_MS = 250
BLOCKS = 48
SEED = 2935517


class Model(Protocol):
    """All answers for one question on a consistent record."""

    def answer(self, p: Point, a: Point, b: Point, /) -> frozenset[int]:
        """Return the entire set of allowed answers."""
        ...


type Setup = Callable[[Case], Model]
type Suite = tuple[Callable[[int], Case], dict[str, Setup]]


def _individual(c: Case) -> list[Row]:
    # The generators for graph methods emit only individual facts.
    return cast("list[Row]", c.facts)


def suites(rows: list[Row]) -> dict[str, Suite]:
    """Use each algorithm only in the domain where it is complete."""
    entities: dict[str, Setup] = {
        "Search": lambda c: cast("Model", Search(_individual(c))),
        "Closure": lambda c: cast("Model", Closure(_individual(c))),
    }
    balanced: dict[str, Setup] = {
        "Matching": lambda c: Matching(Closure(_individual(c))),
        "Ideals": lambda c: Ideals(Closure(_individual(c))),
        "Linear": lambda c: Linear(c.facts),
    }
    general: dict[str, Setup] = {
        "Euclidean": lambda c: Euclidean(c.facts, timeout_ms=BUDGET_MS),
        "Hybrid": lambda c: Hybrid(c.facts, timeout_ms=BUDGET_MS),
    }
    pool = implications(rows)
    return {
        "one": (lambda seed: ordered(seed, count=1), entities),
        "batch": (lambda seed: ordered(seed, count=256), entities),
        "held": (lambda seed: holdout(seed, rows), entities),
        "implied": (lambda seed: implied(seed, rows, pool), entities),
        "pairs": (lambda seed: ordered(seed, width=2, count=48), balanced),
        "nested": (lambda seed: ordered(seed, width=8, count=48), balanced),
        "mixed": (lambda seed: mixed(seed, partial=False), general),
        "partial": (lambda seed: mixed(seed, partial=True), general),
    }


def trial(
    case: Case, methods: dict[str, Setup], rng: Random
) -> Iterator[tuple[str, int, int, int, int, int, int, int]]:
    """Measure construction and whole batches, validating outside the timer."""
    reference = case.reference
    complete = case.complete
    for order, name in enumerate(rng.sample(list(methods), len(methods))):
        setup = methods[name]
        gc.collect()
        start = perf_counter_ns()
        model = setup(case)
        ready = perf_counter_ns()
        answers: list[frozenset[int]]
        try:
            answers = list(starmap(model.answer, case.questions))
        except TimeoutError:
            if len(case.questions) != 1 or name not in {"Hybrid", "Euclidean"}:
                raise
            answers = []
        end = perf_counter_ns()
        del model
        if answers:
            for q, result, expected in zip(
                case.questions, answers, reference, strict=True
            ):
                if (
                    not result
                    or not expected <= result
                    or (complete and result != expected)
                ):
                    raise ValueError((name, q, result, expected))
            complete = True
            reference = answers
        counts = Counter(map(len, answers))
        yield (
            name,
            order,
            ready - start,
            end - ready,
            int(not answers),
            counts[1],
            counts[2],
            counts[3],
        )


def main() -> None:
    """Run all cases single-threaded with randomized method and workload order."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--extra",
        action="store_true",
        help="Run the subsequent unstructured Collection tests separately.",
    )
    parser.add_argument("--blocks", type=int, default=BLOCKS)
    args = parser.parse_args()
    groups: dict[str, Suite] = suites(words(args.words))
    if args.extra:
        graph_methods = {k: v for k, v in groups["nested"][1].items() if k != "Linear"}
        groups = {
            "full": (lambda seed: unstructured(seed, sparse=False), graph_methods),
            "sparse": (lambda seed: unstructured(seed, sparse=True), graph_methods),
        }
    rng = Random(SEED + int(args.extra))
    with args.output.open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "workload",
                "block",
                "seed",
                "facts",
                "queries",
                "method",
                "order",
                "setup_ns",
                "query_ns",
                "timeout",
                "forced",
                "partial",
                "open",
            ]
        )
        for block in range(-1, args.blocks):
            for title in rng.sample(list(groups), len(groups)):
                generate, methods = groups[title]
                seed = rng.getrandbits(60)
                case = generate(seed)
                for result in trial(case, methods, rng):
                    if block >= 0:
                        writer.writerow(
                            (
                                title,
                                block,
                                seed,
                                len(case.facts),
                                len(case.questions),
                                *result,
                            )
                        )
                file.flush()
            print(f"Completed {'warm-up' if block < 0 else block + 1}", flush=True)


if __name__ == "__main__":
    main()
