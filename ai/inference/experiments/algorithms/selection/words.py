"""Benchmark routing whole batches on the pinned Space AI word decisions.

Give all methods the same individual decisions, without assuming that every
question in a batch has the same form. The heterogeneous mix is synthetic.
"""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Reproducible samples.

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations import word_pairs
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.matching import Matching
from ai.inference.experiments.algorithms.selection.dispatch import select

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.inference.experiments.algorithms.benchmark import Model, Setup, Suite
    from ai.inference.experiments.algorithms.cases import Case, Query, Row

SEED = 75472201


def _rows(case: Case) -> list[Row]:
    """Only direct competitors get the guarantee of individual decisions."""
    return cast("list[Row]", case.facts)


def _heterogeneous(
    rows: list[Row],
    implied: Callable[[int], Case],
    shared: Callable[[int], Case],
    random_partner: Callable[[int], Case],
) -> Callable[[int], Case]:
    """Build sampling frames outside the timer, without any search index."""
    neighbors: defaultdict[int, set[int]] = defaultdict(set)
    for p, a, b, _ in rows:
        neighbors[p].update((a, b))
    subjects = [(p, sorted(group)) for p, group in neighbors.items() if len(group) >= 8]
    distances = sorted(
        {(min(p, a), max(p, a)) for p, group in neighbors.items() for a in group}
    )

    def generate(seed: int) -> Case:
        rng = Random(seed)
        questions = implied(rng.getrandbits(60)).questions[:500]
        for pairs in (shared, random_partner):
            questions.extend(pairs(rng.getrandbits(60)).questions[:200])
        # Ask about two observed distances without a shared Entity.
        while len(questions) < 950:
            (a, b), (c, d) = rng.sample(distances, 2)
            if len({a, b, c, d}) == 4:
                questions.append(((a, c), (b, c), (a, d)))
        # Compare nested Collections drawn from a subject's known alternatives.
        for _ in range(50):
            p, members = rng.choice(subjects)
            a, b, c, d, e, f, g, h = rng.sample(members, 8)
            nested: Query = p, ((a, b), (c, d)), ((e, f), (g, h))
            questions.append(nested)
        rng.shuffle(questions)
        return cases.Case(list(rows), questions, [frozenset()] * len(questions))

    return generate


def suites(rows: list[Row]) -> dict[str, Suite]:
    """Include an independent complete-method comparison in each cohort."""
    pool = cases.implications(rows)
    pairs = word_pairs.suites(rows)
    shared, random_partner = pairs["shared"][0], pairs["random"][0]

    def implied(seed: int) -> Case:
        return cases.implied(seed, rows, pool)

    common: dict[str, Setup] = {
        "Select": select,
        "Adaptive": lambda case: select(case, adaptive=True),
    }
    individuals: dict[str, Setup] = {
        **common,
        "Search": lambda case: cast("Model", Search(_rows(case))),
        "Closure": lambda case: cast("Model", Closure(_rows(case))),
    }
    pair_methods: dict[str, Setup] = {
        **common,
        "ClosureOnly": lambda case: select(case, index="closure"),
        "Cross": lambda case: word_pairs.Pairs(_rows(case), cross=True),
        "Ideals": lambda case: Ideals(Closure(_rows(case))),
    }
    heterogeneous: dict[str, Setup] = {
        **common,
        "ClosureOnly": lambda case: select(case, index="closure"),
        "Matching": lambda case: Matching(Search(_rows(case))),
        "Ideals": lambda case: Ideals(Closure(_rows(case))),
    }
    return {
        "words_held": (lambda seed: cases.holdout(seed, rows), individuals),
        "words_implied": (implied, individuals),
        "words_shared": (shared, pair_methods),
        "words_partner": (random_partner, pair_methods),
        "words_mix": (
            _heterogeneous(rows, implied, shared, random_partner),
            heterogeneous,
        ),
    }


if __name__ == "__main__":
    run(
        suites(cases.words(Path(sys.argv[1]))), Path(__file__).with_suffix(".csv"), SEED
    )
