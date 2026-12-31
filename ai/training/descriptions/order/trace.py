"""Explain saved decisions on selected articles, after writing and scoring."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.descriptions.order.audit import Observations, shape
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.ranking import answers, permutation
from ai.training.descriptions.order.write import teaching

if TYPE_CHECKING:
    from ai.training.descriptions.order.ranking import Answer


def explain(x: Answer, memory: Observations) -> None:
    """Trace competing directions and tie breaks on one already written row."""
    points = dict(zip(x.bag, x.points, strict=True))
    print("article", x.ordinal)
    for name, (first, last) in points.items():
        print(name, first, last)
    votes = memory.marks(x)
    print("A B pooled_balance source_sign touching conditional_balance joint_decision")
    for a, b in sorted(memory.preferences):
        if a not in points or b not in points:
            continue
        profile = shape(points[a], points[b])
        cell = memory.preferences[(a, b)]
        agreed = votes["joint"][(a, b)] - votes["joint"][(b, a)]
        print(a, b, cell.total(), profile[2], int(profile[3]), cell[profile], agreed)
    print("rule triples pairs directions whole order")
    for rule in ("short", "joint", "source", "mirror"):
        best = permutation(x.bag, x.winners[rule][0])
        top = dict(memory.scores(best, votes))[rule]
        print(rule, *top[:4], *best)


def trace(study: str, ordinals: set[int]) -> None:
    """Replay counts without giving the response writer access to any label."""
    chosen = [x for x in answers(study) if x.ordinal in ordinals]
    if {x.ordinal for x in chosen} != ordinals:
        raise ValueError("Requested ordinal outside the scored questions")
    memory = Observations(chosen)
    memory.read(teaching(study, WORK))
    for x in chosen:
        explain(x, memory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("dev", "dev-full", "test"))
    parser.add_argument("ordinal", nargs="+", type=int)
    settings = parser.parse_args()
    trace(settings.study, set(settings.ordinal))
