"""Reserve word-disjoint English questions before asking which words are related."""

from __future__ import annotations

from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from multiprocessing import get_context
from typing import TYPE_CHECKING

from ai.training.voynich.construct.conditional.corpus import SMALL, keys, load
from ai.training.voynich.construct.score import save

from .grade import OUT, decide, nouns, ranks
from .positions import METHODS, comparisons, learn, levels, order

if TYPE_CHECKING:
    from collections.abc import Set as AbstractSet

    from ai.training.voynich.construct.score import Values

    from .grade import Decisions

type Bucket = tuple[int, int, int]
type Reserved = tuple[str, str, str, str, str, Decisions]


def reserve(
    x: str,
    buckets: dict[Bucket, list[str]],
    scores: dict[str, Decisions],
    used: set[str],
) -> tuple[str, str, Decisions] | None:
    """Select a single strict choice before learning whether it can be graded."""
    if x in used:
        return None
    best = None
    choice = None
    for group in buckets.values():
        for a, b in combinations((w for w in group if w not in used), 2):
            y, z = sorted((a, b))
            outcomes, agrees = decide(scores[y], scores[z])
            if agrees:
                key = order(f"{x}/{y}/{z}")
                if best is None or key < best:
                    choice = (y, z, outcomes)
                    best = key
    if choice:
        used.update((x, choice[0], choice[1]))
    return choice


def select(sample: str, eligible: AbstractSet[str]) -> list[Reserved]:
    """Use only entry availability from the examiner during question selection."""
    large = sample == "large"
    used: set[str] = set()
    results: list[Reserved] = []
    for name, panel in keys():
        if name != sample or (large and panel != "s0"):
            continue
        train, _ = load(name, panel)
        model = learn(train, 32 if large else 3)
        for x, raw in comparisons(model, 256 if large else None):
            if x in used or x not in eligible:
                continue
            groups: dict[Bucket, list[str]] = defaultdict(list)
            for w, row in raw.items():
                if w in eligible:
                    groups[levels(x, w, row[0], model[w].count)].append(w)
            choice = reserve(x, groups, ranks(raw), used)
            if choice:
                results.append((name, panel, x, *choice))
    return results


def run(sample: str) -> list[Values]:
    """Mark the relation to each alternative after the entire set is fixed."""
    tests = nouns()
    reserved = select(sample, tests["close"].keys())
    rows: list[Values] = []
    for name, panel, x, y, z, decisions in reserved:
        labels = tuple(
            int(not test[x].isdisjoint(test[w]))
            for test in tests.values()
            for w in (y, z)
        )
        rows.append((name, panel, x, y, z, *labels, *decisions))
    return rows


def main() -> None:
    """Keep all reserved triples including those that could not be graded."""
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
        results = pool.map(run, ("large", *SMALL))
        save(
            OUT / "reserved.tsv",
            "sample panel x y z close_y close_z first_y first_z " + " ".join(METHODS),
            (row for group in results for row in group),
        )


if __name__ == "__main__":
    main()
