"""Measure index selection on individual decisions and heterogeneous batches.

Use the adjacent comparisons of a fresh symmetric score matrix. Keeping
only every fourth or twentieth row after shuffling breaks many long chains.
Each batch shares its index, even when the shape changes between questions.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Reproducible trials.
from __future__ import annotations

from functools import partial
from itertools import combinations, pairwise
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.combinations.word_pairs import Pairs
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.matching import Matching
from ai.inference.experiments.algorithms.selection.dispatch import select

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Model, Setup, Suite
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query, Row

SEED = 670123


def _eight(items: list[int]) -> Point:
    a, b, c, d, e, f, g, h = items
    return (((a, b), (c, d)), ((e, f), (g, h)))


def _question(scores: list[list[int]], ids: list[int], kind: str) -> tuple[Query, int]:
    """Give a legal question and signed score with a witness in the generating order."""
    p, q, a, b = ids[:4]
    if kind == "entity":
        return (p, a, b), scores[p][a] - scores[p][b]
    if kind == "pair":
        return ((p, q), a, b), (
            scores[p][a] + scores[q][a] - scores[p][b] - scores[q][b]
        )
    if kind == "disjoint":
        return ((p, q), (a, q), (p, b)), scores[p][a] - scores[q][b]
    if kind != "nested":
        raise ValueError(kind)

    def centroid(items: list[int]) -> int:
        return 8 * sum(scores[p][i] for i in items) - sum(
            scores[i][j] for i, j in combinations(items, 2)
        )

    x, y = ids[1:9], ids[9:17]
    return (p, _eight(x), _eight(y)), centroid(x) - centroid(y)


def generate(seed: int, *, n: int, count: int, kind: str, stride: int = 1) -> Case:
    """For individual questions the full adjacent order forces every answer."""
    rng = Random(seed)
    scores = [[0] * n for _ in range(n)]
    for i, j in combinations(range(n), 2):
        scores[i][j] = scores[j][i] = rng.randrange(100)
    facts: list[Decision] = []
    for p, row in enumerate(scores):
        neighbors = [i for i in range(n) if i != p]
        rng.shuffle(neighbors)
        neighbors.sort(key=row.__getitem__)
        facts.extend((p, a, b, -int(row[a] < row[b])) for a, b in pairwise(neighbors))
    rng.shuffle(facts)

    kinds = [kind] * count
    if kind == "mixed":
        if count % 4:
            raise ValueError("Mixed batches require equal numbers of each kind")
        kinds = ["entity", "pair", "disjoint", "nested"] * (count // 4)
        rng.shuffle(kinds)
    questions: list[Query] = []
    reference: list[frozenset[int]] = []
    for shape in kinds:
        query, score = _question(scores, rng.sample(range(n), 17), shape)
        questions.append(query)
        reference.append(frozenset({(score > 0) - (score < 0)}))
    return Case(
        facts[::stride],
        questions,
        reference,
        complete=kind == "entity" and stride == 1,
    )


def _rows(case: Case) -> list[Row]:
    return cast("list[Row]", case.facts)


def suites() -> dict[str, Suite]:
    """Compare a general dispatcher to direct methods valid for the whole batch."""
    policies: dict[str, Setup] = {
        "Select": select,
        "Adaptive": partial(select, adaptive=True),
    }
    entity: dict[str, Setup] = {
        **policies,
        "Search": lambda c: cast("Model", Search(_rows(c))),
        "Closure": lambda c: cast("Model", Closure(_rows(c))),
    }
    pairs: dict[str, Setup] = {
        **policies,
        "PairsSearch": lambda c: Pairs(_rows(c), cross=True),
        "PairsClosure": lambda c: Pairs(_rows(c), cross=True, closure=True),
        "Ideals": lambda c: Ideals(Closure(_rows(c))),
    }
    general: dict[str, Setup] = {
        **policies,
        "Ideals": lambda c: Ideals(Closure(_rows(c))),
        "Matching": lambda c: Matching(Closure(_rows(c))),
        "ClosureOnly": partial(select, index="closure"),
    }
    return {
        **{
            f"dense_{count}": (
                partial(generate, n=64, count=count, kind="entity"),
                entity,
            )
            for count in (1, 4, 8, 96)
        },
        "quarter": (
            partial(generate, n=128, count=128, kind="entity", stride=4),
            entity,
        ),
        "twentieth": (
            partial(generate, n=128, count=128, kind="entity", stride=20),
            entity,
        ),
        "pairs": (partial(generate, n=80, count=48, kind="pair"), pairs),
        "nested_one": (partial(generate, n=64, count=1, kind="nested"), general),
        "nested_batch": (partial(generate, n=64, count=32, kind="nested"), general),
        "mixed_small": (partial(generate, n=48, count=4, kind="mixed"), general),
        "mixed": (partial(generate, n=64, count=48, kind="mixed"), general),
        "sparse_mix": (
            partial(generate, n=128, count=48, kind="mixed", stride=20),
            {**general, "MatchingSearch": lambda c: Matching(Search(_rows(c)))},
        ),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), SEED)
