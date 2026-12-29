"""Replay the word timings with Python allocation tracing outside the timer."""

from __future__ import annotations

import csv
import gc
import sys
import tracemalloc
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.selection import reuse, words

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup
    from ai.inference.experiments.algorithms.cases import Case

ROOT = Path(__file__).parent
METHODS = {"reuse": ("SearchOnly", "ClosureOnly"), "words": ("Search", "Closure")}


def measure(setup: Setup, case: Case, expected: str) -> tuple[int, int, int]:
    """Trace a fresh index and a full batch, excluding existing input objects."""
    gc.collect()
    tracemalloc.start()
    try:
        model = setup(case)
        retained, build_peak = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        answers = list(starmap(model.answer, case.questions))
        _, query_peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    masks = "".join(str(sum(1 << (v + 1) for v in ans)) for ans in answers)
    if masks != expected:
        raise ValueError("Answer sets changed during memory replay")
    return retained, build_peak, query_peak


def replay(path: Path, output: Path) -> None:
    """Replay both methods on every saved block in its original order."""
    rows = cases.words(path)
    with output.open("x", newline="", encoding="utf-8") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(
            [
                "suite",
                "block",
                "seed",
                "queries",
                "method",
                "index_bytes",
                "build_peak_bytes",
                "query_peak_bytes",
            ]
        )
        for experiment, suites in (
            ("reuse", reuse.suites(rows)),
            ("words", words.suites(rows)),
        ):
            with (ROOT / f"{experiment}.csv").open(
                newline="", encoding="utf-8"
            ) as source:
                for row in csv.DictReader(source):
                    name = row["suite"]
                    method = row["method"]
                    if method not in METHODS[experiment] or (
                        experiment == "words" and name != "words_implied"
                    ):
                        continue
                    generate, methods = suites[name]
                    case = generate(int(row["seed"]))
                    sizes = measure(methods[method], case, row["masks"])
                    writer.writerow(
                        [
                            name,
                            row["block"],
                            row["seed"],
                            len(case.questions),
                            method,
                            *sizes,
                        ]
                    )
                    dest.flush()


if __name__ == "__main__":
    replay(Path(sys.argv[1]), Path(sys.argv[2]))
