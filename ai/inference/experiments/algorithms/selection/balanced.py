"""Benchmark algorithm selection on batches with balanced Collection decisions.

Draws from fixed-alternative cycles, repeated alternatives and two-link proofs
reuse the generators from the propagation study. The new grid workloads keep
the same sixteen sites within each trial. For two of these workloads we order
all 120 pair distances and ask individual and disjoint comparisons. One adds a
single irreducible sum after the order decisions. In the third workload we
sample individual and pair-subject questions with no planted proofs.

Each trial includes Linear as a check on the entire answer set, even where the
grid only provides one witness. No setup function sees the generated labels of
the correct answers or the text of upcoming questions.
"""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Reproducible trials.

from __future__ import annotations

from functools import partial
from itertools import combinations, pairwise
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation import (
    crossover,
    cycles,
    general_agreement,
)
from ai.inference.experiments.algorithms.propagation.disjoint import (
    Disjoint,
    _question,  # ruff: ignore[import-private-name]  # Reuse the legal pair comparison.
)
from ai.inference.experiments.algorithms.selection.dispatch import select

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.inference.experiments.algorithms.benchmark import Setup, Suite
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query

SEED = 81934721
_IDS = range(16)


def _grid(seed: int, *, ordered: bool, extra: bool = False) -> Case:
    """Keep both kinds of subject within a batch of 24 fresh questions."""
    rng = Random(seed)
    sites = rng.sample(range(121), len(_IDS))

    def position(p: Point) -> tuple[int, int]:
        if isinstance(p, int):
            return 2 * (sites[p] % 11), 2 * (sites[p] // 11)
        (a, b), (c, d) = map(position, p)
        return (a + c) // 2, (b + d) // 2

    def distance(p: Point, q: Point) -> int:
        (a, b), (c, d) = position(p), position(q)
        return (a - c) ** 2 + (b - d) ** 2

    def decide(q: Query) -> Decision:
        p, x, y = q
        delta = distance(p, x) - distance(p, y)
        return p, x, y, (delta > 0) - (delta < 0)

    facts: list[Decision] = []
    questions: list[Query] = []
    if ordered:
        edges = list(combinations(_IDS, 2))
        rng.shuffle(edges)
        edges.sort(key=lambda edge: distance(*edge))
        facts.extend(decide(_question(a, b)) for a, b in pairwise(edges))
        rng.shuffle(facts)
        unseen = [_question(a, b) for i, a in enumerate(edges) for b in edges[i + 2 :]]
        for kind in (int, tuple):
            sample = rng.sample([q for q in unseen if isinstance(q[0], kind)], 12)
            questions.extend(
                (p, x, y) if rng.randrange(2) else (p, y, x) for p, x, y in sample
            )
        rng.shuffle(questions)
        if extra:
            i, j, x, y = rng.sample(_IDS, 4)
            facts.append(decide(((i, j), x, y)))
    else:
        questions = _mixed(rng)
        facts.extend(map(decide, questions[24:]))
        rng.shuffle(facts)
        questions = questions[:24]

        rng.shuffle(questions)
    reference = [frozenset({decide(q)[3]}) for q in questions]
    return Case(facts, questions, reference, complete=ordered)


def _mixed(rng: Random) -> list[Query]:
    seen: set[Query] = set()
    questions: list[Query] = []
    while len(questions) < 64:
        i, j, x, y = rng.sample(_IDS, 4)
        p: Point = (min(i, j), max(i, j)) if len(questions) % 2 else i
        if (p, x, y) not in seen and (p, y, x) not in seen:
            seen.add((p, x, y))
            questions.append((p, x, y))
    return questions


def _suite(generate: Callable[[int], Case], **direct: Setup) -> Suite:
    return generate, {
        "Select": select,
        "Rules": partial(select, rules=True),
        "Adaptive": partial(select, adaptive=True),
        "Linear": lambda c: Linear(c.facts),
        **direct,
    }


def suites() -> dict[str, Suite]:
    """Pair three selection policies with explicit, applicable baselines."""
    return {
        "odd": _suite(
            lambda s: cycles.generate(s, "odd"),
            Signed=lambda c: cycles.Signed(c.facts),
            SignedClosure=lambda c: cycles.Signed(c.facts, closure=True),
        ),
        "even": _suite(
            lambda s: cycles.generate(s, "even"),
            Signed=lambda c: cycles.Signed(c.facts),
            SignedClosure=lambda c: cycles.Signed(c.facts, closure=True),
        ),
        "orders": _suite(
            lambda s: _grid(s, ordered=True),
            Disjoint=lambda c: Disjoint(c.facts),
        ),
        "extra": _suite(
            lambda s: _grid(s, ordered=True, extra=True),
            Disjoint=lambda c: Disjoint(c.facts),
        ),
        "unanimous": _suite(
            lambda s: crossover.generate(s, 24),
            Seeded=lambda c: crossover.seeded(c.facts),
        ),
        "opposed": _suite(
            lambda s: crossover.generate(s, 0),
            Seeded=lambda c: crossover.seeded(c.facts),
        ),
        "regrouped": _suite(
            lambda s: general_agreement.generate(
                s, hits=12, reverse=True, overlap=False, regrouped=True
            ),
            Indexed=lambda c: general_agreement.Indexed(c.facts),
        ),
        "grid": _suite(lambda s: _grid(s, ordered=False)),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), SEED)
