"""Diagnose the effect of conditioning on agreement with imbalanced rival sets."""

from __future__ import annotations

from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from itertools import permutations
from multiprocessing import get_context
from statistics import mean
from typing import TYPE_CHECKING

from ai.training.voynich.construct.conditional.corpus import SMALL, keys, load
from ai.training.voynich.construct.score import save

from .grade import OUT, nouns, ranks
from .positions import comparisons, learn, levels, order

if TYPE_CHECKING:
    from ai.training.voynich.construct.score import Values

    from .grade import Decisions, Labels
    from .positions import Positions, Scores

type Group = tuple[list[str], set[str]]
type Edge = tuple[str, str]


def supported(
    x: str,
    model: dict[str, Positions],
    raw: dict[str, Scores],
    scores: dict[str, Decisions],
    labels: Labels,
) -> tuple[list[Group], list[Edge]]:
    """Retain matched groups with both grades and at least one high confidence choice."""
    buckets: dict[tuple[int, int, int], list[str]] = defaultdict(list)
    for w, row in raw.items():
        if w in labels:
            buckets[levels(x, w, row[0], model[w].count)].append(w)
    groups = []
    edges = []
    for words in buckets.values():
        related = {w for w in words if not labels[x].isdisjoint(labels[w])}
        if not related or len(related) == len(words):
            continue
        winners = [
            (y, z)
            for y, z in permutations(words, 2)
            if all(scores[y][k] > scores[z][k] for k in (-1, -2, -3))
        ]
        if winners:
            groups.append((words, related))
            edges.extend(winners)
    return groups, sorted(edges, key=lambda p: order(f"{x}/{min(p)}/{max(p)}"))


@dataclass
class Replay:
    """Keep selection and scoring identical under each reassignment."""

    used: set[str] = field(default_factory=set)
    credits: dict[str, list[float]] = field(default_factory=lambda: defaultdict(list))
    comparisons: int = 0
    right: int = 0
    selected: int = 0
    correct: int = 0
    winners: int = 0
    related: int = 0

    def add(self, panel: str, x: str, edges: list[Edge], yes: set[str]) -> None:
        """Score only edges whose endpoints have opposite grades in this draw."""
        winners = []
        for y, z in edges:
            if (y in yes) != (z in yes):
                winners.append(y)
                if self.used.isdisjoint((x, y, z)):
                    self.used.update((x, y, z))
                    self.selected += 1
                    self.correct += int(y in yes)
        if winners:
            n = sum(w in yes for w in winners)
            self.comparisons += len(winners)
            self.right += n
            self.winners += len(set(winners))
            self.related += len(set(winners) & yes)
            self.credits[panel].append(n / len(winners))

    def report(self) -> Values:
        """Average target accuracy within folds, keeping raw counts separately."""
        return (
            self.comparisons,
            self.right,
            sum(map(len, self.credits.values())),
            f"{mean(mean(v) for v in self.credits.values()):.9f}",
            self.winners,
            self.related,
            self.selected,
            self.correct,
        )


def reassign(groups: list[Group], draw: int, prefix: str) -> set[str]:
    """Keep the number related fixed in each group while permuting the labels."""
    yes = set()
    for words, related in groups:
        if draw:
            names = sorted(words, key=lambda w: order(f"{prefix}/{draw}/{w}"))
            yes.update(names[: len(related)])
        else:
            yes.update(related)
    return yes


def run(sample: str) -> list[Values]:
    """Repeat observed grading in draw zero before changing any labels."""
    results = {name: [Replay() for _ in range(40)] for name in nouns()}
    for name, panel in keys():
        if name != sample:
            continue
        train, _ = load(name, panel)
        model = learn(train, 3)
        for x, raw in comparisons(model, None):
            scores = ranks(raw)
            for test, labels in nouns().items():
                if x not in labels:
                    continue
                groups, edges = supported(x, model, raw, scores, labels)
                if not edges:
                    continue
                for draw, replay in enumerate(results[test]):
                    yes = reassign(groups, draw, f"{sample}/{panel}/{x}")
                    replay.add(panel, x, edges, yes)
    return [
        (sample, test, draw, *replay.report())
        for test, draws in results.items()
        for draw, replay in enumerate(draws)
    ]


def main() -> None:
    """Record actual and permuted scores by sample."""
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
        save(
            OUT / "diagnostic.tsv",
            "sample test draw n right targets mean winners related disjoint correct",
            (r for rows in pool.map(run, SMALL) for r in rows),
        )


if __name__ == "__main__":
    main()
