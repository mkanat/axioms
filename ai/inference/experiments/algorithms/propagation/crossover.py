"""Vary the fraction of balanced queries settled by graph paths and Agreement.

Every trial uses 16 disjoint triples of a member, a partner and an
intermediate option, plus two common alternatives. The pair ties between
the alternatives. A two-step chain through the intermediate option
reveals the partner's strict answer. The direct control states that
answer explicitly and retains one edge to the intermediate option.

Queries compare the same alternatives for balanced trees of four members.
Each member's signed difference is the negative of its partner's. We can
vary its magnitude independently, placing the intermediate option halfway
between the partner's scores. Thus if three members agree and the fourth
opposes, all three answers are possible. Unanimous members force a strict
preference. All rows balance, so these scores have Euclidean realizations.
"""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Reproducible trials.

from __future__ import annotations

import csv
import os
import sys
from itertools import starmap
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.chains import Search
from ai.inference.experiments.algorithms.combinations.agreement import Agreement
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.integrated import Integrated

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite


def seeded(facts: list[Decision]) -> Agreement:
    """Seed Agreement once with member answers from the individual subgraph."""
    graph = Search(
        [
            (p, x, y, v)
            for p, x, y, v in facts
            if isinstance(p, int) and isinstance(x, int) and isinstance(y, int)
        ]
    )
    seeds: list[Decision] = []
    for p, x, y, _ in facts:
        if isinstance(p, tuple) and isinstance(x, int) and isinstance(y, int):
            for member in p:
                if isinstance(member, int) and member not in {x, y}:
                    signs = graph.answer(member, x, y)
                    if len(signs) == 1:
                        seeds.append((member, x, y, next(iter(signs))))
    return Agreement([*facts, *seeds])


def generate(seed: int, hits: int, *, direct: bool = False) -> Case:
    """Draw 24 distinct four-member sets, with exactly hits unanimous."""
    rng = Random(seed)
    members = (list(range(2, 10)), list(range(10, 18)))
    facts: list[Decision] = []
    for group, sign in zip(members, (1, -1), strict=True):
        for i in group:
            partner, intermediate = i + 16, i + 32
            facts.extend(
                [
                    ((i, partner), 0, 1, 0),
                    (partner, 0, intermediate, sign),
                    (partner, 0 if direct else intermediate, 1, sign),
                ]
            )
    rng.shuffle(facts)
    seen: set[frozenset[int]] = set()
    rows: list[tuple[Query, frozenset[int]]] = []
    while len(rows) < 24:
        side = rng.randrange(2)
        group = rng.sample(members[side], 4)
        unanimous = len(rows) < hits
        if not unanimous:
            group[3] = rng.choice(members[1 - side])
        key = frozenset(group)
        if key in seen:
            continue
        seen.add(key)
        rng.shuffle(group)
        subject = ((group[0], group[1]), (group[2], group[3]))
        first = rng.randrange(2)
        expected = (
            frozenset({-1 if first == side else 1})
            if unanimous
            else frozenset({-1, 0, 1})
        )
        rows.append(((subject, first, 1 - first), expected))
    rng.shuffle(rows)
    return Case(facts, [q for q, _ in rows], [r for _, r in rows], complete=True)


def suites() -> dict[str, Suite]:
    """Compare earlier methods, one pass of graph seeding and full feedback."""

    def cohort(hits: int, *, direct: bool = False) -> Suite:
        return (
            lambda seed: generate(seed, hits, direct=direct),
            {
                "Linear": lambda c: Linear(c.facts),
                "Agreement": lambda c: Agreement(c.facts),
                "Seeded": lambda c: seeded(c.facts),
                "Integrated": lambda c: Integrated(c.facts),
                "NoLocal": lambda c: Integrated(c.facts, local=False),
            },
        )

    return {
        **{f"hits{i}": cohort(i) for i in range(0, 25, 6)},
        "direct": cohort(24, direct=True),
    }


def coverage(path: Path) -> None:
    """Replay all shortcut methods on the recorded seeds, counting exact fallbacks."""
    design = suites()
    counts: dict[tuple[str, str], int] = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            suite, method = row["suite"], row["method"]
            if method == "Linear":
                continue
            make, methods = design[suite]
            case = make(int(row["seed"]))
            model = methods[method](case)
            if list(starmap(model.answer, case.questions)) != case.reference:
                raise ValueError(row)
            if isinstance(model, Integrated):
                misses = model.fallback_calls
            elif isinstance(model, Agreement):
                misses = len(case.questions) - model.hits
            else:
                raise TypeError(method)
            key = suite, method
            counts[key] = counts.get(key, 0) + misses
    for key, total in sorted(counts.items()):
        print(*key, total)


if __name__ == "__main__":
    output = Path(__file__).with_suffix(".csv")
    if "--coverage" in sys.argv:
        coverage(Path(os.environ.get("INFERENCE_RESULTS", output.parent)) / output.name)
    else:
        run(suites(), output, 31012)
