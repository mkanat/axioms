"""Compare one-shot policies on mixed questions under a common 250 ms deadline.

Every trial builds a fresh model. Charge both setup and query to the budget
when reading the results. Missing masks mean the method did not finish.
Run with a CSV path to check all returned answers against untimed references
and establish the possible answers even where all methods missed the deadline.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.combinations.runner import (
    BLOCKS,
    BUDGET_MS,
    run,
)
from ai.inference.experiments.algorithms.combinations.triangle import Triangle
from ai.inference.experiments.algorithms.geometry import Euclidean, Hybrid
from ai.inference.experiments.algorithms.propagation import (
    feedback,
    randomized,
    weakbench,
)
from ai.inference.experiments.algorithms.propagation.collisions import Collision
from ai.inference.experiments.algorithms.propagation.integrated import Integrated
from ai.inference.experiments.algorithms.propagation.reroute import Restart
from ai.inference.experiments.algorithms.replay import by_gram
from ai.inference.experiments.algorithms.selection.dispatch import select

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup, Suite
    from ai.inference.experiments.algorithms.cases import Case

SEED = 831705


def suites() -> dict[str, Suite]:
    """Test selected methods against direct calls on random and planted records."""
    common: dict[str, Setup] = {
        "Select": select,
        "Rules": partial(select, rules=True),
        "Adaptive": partial(select, adaptive=True),
        "Hybrid": lambda c: Hybrid(c.facts, timeout_ms=BUDGET_MS),
    }
    restart: dict[str, Setup] = {
        "Restart": lambda c: Restart(c.facts, timeout_ms=BUDGET_MS),
    }
    planted: dict[str, Setup] = {
        **common,
        "Integrated": lambda c: Integrated(c.facts, timeout_ms=BUDGET_MS),
    }
    return {
        "triple": (
            lambda seed: randomized.generate(seed, 3, 4),
            {**common, "Triangle": lambda c: Triangle(c.facts, timeout_ms=BUDGET_MS)},
        ),
        "square": (lambda seed: randomized.generate(seed, 4, 8), common),
        "line": (lambda seed: randomized.generate(seed, 4, 8, line=True), common),
        "five": (lambda seed: randomized.generate(seed, 5, 6), {**common, **restart}),
        "feedback": (feedback.mixed, planted),
        "open": (partial(feedback.mixed, broken=True), planted),
        "nested": (partial(feedback.mixed, nested=True), {**planted, **restart}),
        "partial": (
            weakbench.suites()["partial"][0],
            {**common, "Collision": lambda c: Collision(c.facts, timeout_ms=BUDGET_MS)},
        ),
    }


def reference(name: str, case: Case, seed: int) -> frozenset[int]:
    """Use complete planted answers or independently test all three signs."""
    if case.complete:
        return case.reference[0]
    if name == "triple":
        return Euclidean(case.facts).answer(*case.questions[0])
    if name == "five":
        return randomized._relabel(case, seed)  # ruff: ignore[private-member-access]  # Direct coordinates with permuted labels.
    if name in {"square", "line"}:
        return by_gram(case)
    raise ValueError(name)


def replay(path: Path) -> None:
    """Replay outside the timer, retaining every deadline miss in the raw CSV."""
    design = suites()
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if {row["suite"] for row in rows} != set(design):
        raise ValueError("Incomplete suite registry")
    for name, (make, methods) in design.items():
        counts: Counter[str] = Counter()
        subset = [r for r in rows if r["suite"] == name]
        if (
            len(subset) != BLOCKS * len(methods)
            or len({r["seed"] for r in subset}) != BLOCKS
        ):
            raise ValueError(f"Incomplete or repeated blocks in {name}")
        for block in range(BLOCKS):
            trial = [r for r in subset if int(r["block"]) == block]
            (seed,) = {int(r["seed"]) for r in trial}
            case = make(seed)
            expected = reference(name, case, seed)
            mask = str(sum(1 << (v + 1) for v in expected))
            if (
                not case.reference[0] <= expected
                or any(r["masks"] not in {"", mask} for r in trial)
                or {r["method"] for r in trial} != set(methods)
                or len(trial) != len(methods)
            ):
                raise ValueError(trial, expected)
            counts[("forced", "partial", "open")[len(expected) - 1]] += 1
            if not any(
                r["masks"]
                and int(r["setup_ns"]) + int(r["query_ns"]) <= BUDGET_MS * 1_000_000
                for r in trial
            ):
                counts["missed by all"] += 1
        print(name, dict(counts), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        replay(Path(sys.argv[1]))
    else:
        run(suites(), Path(__file__).with_suffix(".csv"), SEED)
