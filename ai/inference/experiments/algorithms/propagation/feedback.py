"""Test whether revisiting a rule after another rule fires improves inference."""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Reproducible inputs.
from __future__ import annotations

import csv
import os
import sys
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations.agreement import Agreement
from ai.inference.experiments.algorithms.combinations.elimination import Elimination
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.geometry import Hybrid
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.integrated import Integrated

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup, Suite
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query


def _case(
    rng: Random, facts: list[Decision], queries: list[Query], *, forced: bool
) -> Case:
    """Randomize order and orientation. Forced queries initially favor the first."""
    rng.shuffle(facts)
    rng.shuffle(queries)
    for i, (p, x, y, v) in enumerate(facts):
        if rng.randrange(2):
            facts[i] = p, y, x, -v
    reference = []
    for i, (p, x, y) in enumerate(queries):
        reverse = rng.randrange(2)
        if reverse:
            queries[i] = p, y, x
        reference.append(frozenset({1 if reverse else -1} if forced else {-1, 0, 1}))
    return Case(facts, queries, reference, complete=True)


def chain(seed: int, *, broken: bool = False, batch: bool = False) -> Case:
    """Alternate Reverse Agreement and transitivity for ten links.

    Let t_i = d²(s_i,a_{i+1}) - d²(s_i,a_i). Start with t_0 > 0.
    The tie for (s_i,s_{i+1}) fixes the opposite gap at s_{i+1}.
    The next preference makes t_{i+1} > t_i. Reversing the middle
    preference breaks the implication and permits any terminal sign.
    Any such sequence is realizable. Each subject has independent
    squared-distance scores to the alternatives and all rows balance.
    """
    if broken and batch:
        raise ValueError("Only the terminal question is tested for a broken chain")
    rng = Random(seed)
    ids = rng.sample(range(23), 23)
    s, a = ids[:11], ids[11:]
    facts: list[Decision] = [(s[0], a[0], a[1], -1)]
    for i in range(10):
        facts.extend(
            (
                ((s[i], s[i + 1]), a[i], a[i + 1], 0),
                (s[i + 1], a[i], a[i + 2], 1 if broken and i == 4 else -1),
            )
        )
    indices = range(1, 11) if batch else [10]
    queries: list[Query] = [(s[i], a[i], a[i + 1]) for i in indices]
    return _case(rng, facts, queries, forced=not broken)


def mixed(seed: int, *, broken: bool = False, nested: bool = False) -> Case:
    """Require Reverse Agreement, a local triangle and a weak graph edge.

    (A,D) and D both tie B with (A,C), so A ties them. Hence BA <= BC.
    With BC < BD the query is forced. The nested variant uses a fifth
    Entity E and a decision placing E at (A,D). A witness in both cases
    is A,B,C,D,E = 0,1,2,6,3. With BC > BD the four-Entity answer is open.
    Explicit drawings for all three signs are in test_feedback.py.
    """
    rng = Random(seed)
    a, b, c, d, e = rng.sample(range(5), 5)
    pair = a, d
    midpoint = a, c
    facts: list[Decision] = [
        (e if nested else pair, b, midpoint, 0),
        (d, b, midpoint, 0),
        (b, c, d, 1 if broken else -1),
    ]
    if nested:
        facts.append((e, pair, (e, pair), 0))
    return _case(rng, facts, [(b, a, d)], forced=not broken)


class Timed:
    """Enforce the same wall-clock cutoff including setup on single queries."""

    def __init__(self, setup: Setup, case: Case) -> None:
        """Start the deadline immediately before building the index."""
        self.deadline = perf_counter() + BUDGET_MS / 1000
        self.model = setup(case)

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Count a late answer as a timeout."""
        result = self.model.answer(p, x, y)
        if perf_counter() > self.deadline:
            raise TimeoutError
        return result


def _timed(setup: Setup) -> Setup:
    return lambda case: Timed(setup, case)


def suites() -> dict[str, Suite]:
    """Test forcing and misses. Allow reuse of derived facts only within a batch."""
    rules: dict[str, Setup] = {
        "Once": lambda c: Integrated(c.facts, repeat=False),
        "NoGraph": lambda c: Integrated(c.facts, graph=False),
        "NoAgreement": lambda c: Integrated(c.facts, agreement=False),
        "Full": lambda c: Integrated(c.facts),
    }
    balanced: dict[str, Setup] = {
        "Linear": lambda c: Linear(c.facts),
        "Agreement": lambda c: Agreement(c.facts),
        **rules,
    }
    geometric: dict[str, Setup] = {
        "Hybrid": lambda c: Hybrid(c.facts, timeout_ms=BUDGET_MS),
        "Elimination": lambda c: Elimination(c.facts, timeout_ms=BUDGET_MS),
        "NoLocal": lambda c: Integrated(c.facts, local=False),
        "NoWeak": lambda c: Integrated(c.facts, weak=False),
        **rules,
    }
    nested: dict[str, Setup] = {
        "Hybrid": geometric["Hybrid"],
        "Elimination": geometric["Elimination"],
        "NoSubstitution": lambda c: Integrated(c.facts, substitution=False),
        "Once": rules["Once"],
        "Full": rules["Full"],
    }
    single = {k: _timed(v) for k, v in balanced.items()}
    small = {k: _timed(v) for k, v in geometric.items()}
    return {
        "chain": (chain, single),
        "broken": (lambda seed: chain(seed, broken=True), single),
        "batch": (lambda seed: chain(seed, batch=True), balanced),
        "mixed": (mixed, small),
        "open": (lambda seed: mixed(seed, broken=True), small),
        "nested": (
            lambda seed: mixed(seed, nested=True),
            {k: _timed(v) for k, v in nested.items()},
        ),
    }


def coverage(path: Path) -> None:
    """Replay integrated methods outside timing to count calls to fallback."""
    registry = suites()
    totals: Counter[tuple[str, str]] = Counter()
    fallbacks: Counter[tuple[str, str]] = Counter()
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            group, name = row["suite"], row["method"]
            if name in {"Linear", "Agreement", "Hybrid", "Elimination"}:
                continue
            make, solvers = registry[group]
            case = make(int(row["seed"]))
            solver = solvers[name](case)
            model = solver.model if isinstance(solver, Timed) else solver
            if not isinstance(model, Integrated):
                raise TypeError(name)
            for q, ref in zip(case.questions, case.reference, strict=True):
                try:
                    result = model.answer(*q)
                except TimeoutError:  # ruff: ignore[try-except-continue]  # Count the attempt.
                    continue
                if result != ref:
                    raise ValueError((name, q, result, ref))
            totals[(group, name)] += len(case.questions)
            fallbacks[(group, name)] += model.fallback_calls
    for key in sorted(totals):
        print(*key, fallbacks[key], "fallbacks in", totals[key], "questions")


if __name__ == "__main__":
    output = Path(__file__).with_suffix(".csv")
    if "--coverage" in sys.argv:
        coverage(Path(os.environ.get("INFERENCE_RESULTS", output.parent)) / output.name)
    else:
        run(suites(), output, 31002)
