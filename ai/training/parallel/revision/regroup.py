"""Evaluate the changed unit on the earlier prompt panels."""

from __future__ import annotations

import argparse
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.parallel.revision.blocks import decide, examples, project, rank
from ai.training.parallel.revision.panel import FAMILIES, HERE, Trial, read

if TYPE_CHECKING:
    from ai.training.parallel.revision.panel import Case


def check(case: Case, *, show: bool) -> Trial:
    """Record the same set of distinct reference endings as in the first panel."""
    records = examples(case.text)
    outputs = decide(records)
    possible = any(project(r, separate=False) == case.answer for r in records)
    if show:
        print(
            case.name,
            "want",
            case.answer,
            "whole",
            outputs["whole"],
            "split",
            outputs["split_whole"],
        )
        for r in records:
            print("source", r.ending, "offers", project(r, separate=False), rank(r))
    return Trial(outputs, case.answer, possible)


def report(label: str, items: list[tuple[Trial, Trial]]) -> None:
    """Give both exact reference credit and unambiguous paired success."""
    print(
        label,
        len(items),
        "pairs",
        "available",
        sum(q.available for p in items for q in p),
        "both",
        sum(x.available and y.available for x, y in items),
    )
    for rule in items[0][0].market:
        score = Fraction()
        both = same = unique = 0
        for x, y in items:
            for q in (x, y):
                if q.need in q.market[rule]:
                    score += Fraction(1, len(q.market[rule]))
                unique += len(q.market[rule]) == 1
            a, b = x.market[rule], y.market[rule]
            both += a == [x.need] and b == [y.need]
            same += set(a) == set(b)
        print(rule, float(score), both, same, unique)


def replay(*, show: bool) -> None:
    """Keep all prior requests, even when the records change."""
    total = []
    for family in FAMILIES:
        trials = [
            (check(a, show=show), check(b, show=show))
            for version in ("a", "b")
            for a, b in read(HERE / f"{family}_{version}.tsv")
        ]
        report(family, trials)
        total.extend(trials)
    report("all", total)
    original = [
        (check(a, show=False), check(b, show=False))
        for panel in ("a", "c")
        for a, b in read(HERE.parent / f"novel_{panel}.tsv", old=True)
    ]
    report("A+C", original)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", action="store_true")
    replay(show=parser.parse_args().examples)
