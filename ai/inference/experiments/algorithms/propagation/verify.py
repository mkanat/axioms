"""Regenerate the randomized design and verify every recorded answer against its case."""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Replay the shared runner's sampling.
from __future__ import annotations

import csv
import os
import sys
from importlib import import_module
from itertools import chain
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.propagation import compare, confirm
from ai.inference.experiments.algorithms.propagation.propagate import legal

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Suite
    from ai.inference.experiments.algorithms.cases import Case


SEEDS = {
    "feedback": 31002,
    "substitution": 31001,
    "resubstitute": 31000,
    "weakbench": 31003,
    "collisions": 31013,
    "disjoint": 31004,
    "words": 31008,
    "general_agreement": 31006,
    "crossover": 31012,
    "cycles": 31014,
    "incremental": 31005,
    "shortest": 31011,
    "randomized": 31007,
    "reroute": 31107,
}


def suites(name: str) -> dict[str, Suite]:
    """Look up the workloads and methods in the benchmark module."""
    return cast(
        "dict[str, Suite]",
        import_module(
            f"ai.inference.experiments.algorithms.propagation.{name}"
        ).suites(),
    )


def write_design() -> None:
    """Produce a solver-independent manifest for compare.py."""
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["experiment", "suite", "methods"])
    for name in SEEDS:
        for workload, (_, methods) in suites(name).items():
            writer.writerow([name, workload, " ".join(methods)])


def check(case: Case, record: compare.Record, seed: int, order: list[str]) -> None:
    """Check every reported set or witness, preserving unanswered cases."""
    for p, x, y, *_ in chain(case.facts, case.questions):
        if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
            valid = len({p, x, y}) == 3
        else:
            valid = legal(p, x, y)
        if not valid:
            raise ValueError(("Participation", seed, p, x, y))
    for i, method in enumerate(order):
        row = record[method]
        if row[:4] != (seed, len(case.facts), len(case.questions), i):
            raise ValueError((method, row[:4]))
        if not row.masks:
            continue
        for digit, ref in zip(row.masks, case.reference, strict=True):
            expected = sum(1 << (s + 1) for s in ref)
            if (int(digit) & expected) != expected or (
                case.complete and int(digit) != expected
            ):
                raise ValueError((method, seed, ref, digit))


def verify(name: str, groups: compare.Groups, plan: compare.Plan) -> None:
    """Also check the randomly chosen workload order, method order and seeds."""
    registry = suites(name)
    if {w: tuple(s[1]) for w, s in registry.items()} != {
        w: v for (tag, w), v in plan.items() if tag == name
    }:
        raise ValueError(name)
    rng = Random(SEEDS[name])
    total = answered = exact = 0
    for index in range(-1, compare.BLOCKS):
        for workload in rng.sample(list(registry), len(registry)):
            sample, methods = registry[workload]
            seed = rng.getrandbits(60)
            order = rng.sample(list(methods), len(methods))
            if index < 0:
                continue
            limited, blocks = groups[(name, workload)]
            record = blocks[index]
            case = sample(seed)
            check(case, record, seed, order)
            total += len(case.questions)
            if case.complete:
                exact += len(case.questions)
            if any(r.finished(limited=limited) for r in record.values()):
                answered += len(case.questions)
    print(
        name,
        total,
        "questions,",
        answered,
        "with a timely answer,",
        exact,
        "with exact generator reference",
        flush=True,
    )


def verify_confirmation(folder: Path) -> None:
    """Reconstruct the schedule for the independent completion experiment."""
    registry = confirm.suites()
    sample, methods = registry["five"]
    layout = {("confirm", "five"): tuple(methods)}
    _, blocks = compare.read(folder, layout, size=len(confirm.SEEDS) * compare.BLOCKS)[
        ("confirm", "five")
    ]
    for batch, initial in enumerate(confirm.SEEDS):
        rng = Random(initial)
        for i in range(-1, compare.BLOCKS):
            rng.sample(list(registry), 1)
            seed = rng.getrandbits(60)
            order = rng.sample(list(methods), len(methods))
            if i >= 0:
                check(sample(seed), blocks[batch * compare.BLOCKS + i], seed, order)
    print("confirmation", len(blocks), "questions")


if __name__ == "__main__":
    if "--design" in sys.argv:
        write_design()
    else:
        layout = compare.design()
        data = compare.read(
            Path(os.environ.get("INFERENCE_RESULTS", compare.ROOT)), layout
        )
        for experiment in SEEDS:
            verify(experiment, data, layout)
        verify_confirmation(Path(os.environ.get("INFERENCE_RESULTS", compare.ROOT)))
