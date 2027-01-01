"""Repeat noun choices with equal numbers of opportunities for a dictionary match."""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct.data import MAIN
from ai.training.voynich.construct.score import save

from . import corpus
from .meaning.grade import HEADER, Exam, Totals, choices, decide, nouns, ranks
from .meaning.positions import comparisons, learn, levels

if TYPE_CHECKING:
    from ai.training.voynich.construct.score import Values


def compare(panel: str) -> list[Values]:
    """Grade the same trained rankings. Split only on the examiner's side."""
    train, _ = corpus.load("large", panel)
    model = learn(train, 32)
    labels = nouns()
    counts = {
        w: sum(s.isdecimal() for s in senses) for w, senses in labels["close"].items()
    }
    if min(counts.values()) < 1:
        raise ValueError("Expected at least one noun sense for each spelling")
    tests = {name: Exam(rows) for name, rows in labels.items()}
    totals = {
        (test, subset): Totals()
        for test in tests
        for subset in ("all", "equal", "more", "fewer", "match")
    }
    for x, raw in comparisons(model, 256):
        groups = {w: levels(x, w, r[0], model[w].count) for w, r in raw.items()}
        scores = ranks(raw)
        for test, exam in tests.items():
            by_group = {
                name: Counter[tuple[int, ...]]()
                for name in ("all", "equal", "more", "fewer", "match")
            }
            for y, z in choices(x, groups, exam):
                decision, _ = decide(scores[y], scores[z])
                by_group["all"][decision] += 1
                if counts[y] == counts[z]:
                    by_group["equal"][decision] += 1
                elif counts[y] > counts[z]:
                    by_group["more"][decision] += 1
                else:
                    by_group["fewer"][decision] += 1
                if (
                    len(exam.labels[y]) == len(exam.labels[z])
                    and counts[y] == counts[z]
                ):
                    by_group["match"][decision] += 1
            for name, group in by_group.items():
                totals[(test, name)].add(group)
    return [
        ("large", panel, test, subset, len(model), *r)
        for (test, subset), summary in totals.items()
        for r in summary.report()
    ]


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5, mp_context=get_context("spawn")) as workers:
        tables = list(workers.map(compare, MAIN))
    save(
        Path(__file__).with_suffix(".tsv"),
        HEADER,
        (r for table in tables for r in table),
    )
