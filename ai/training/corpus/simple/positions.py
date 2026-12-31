"""Repeat the page comparison with disjoint starts and origins at both ends."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.simple.pair import COHORTS, EVALUATION, folder
from ai.training.corpus.simple.scale import Row, contrast, issue, pages, swaps
from ai.training.corpus.simple.source import DEST

if TYPE_CHECKING:
    from ai.training.corpus.simple.scale import Page, Source

type Table = dict[Row, Row | None]


class Directions(NamedTuple):
    """Answers before inspecting any target words."""

    whole: Table
    first: Table
    last: Table


def directions(source: Source) -> Directions:
    """Keep the nearest eligible row even when it vetoes an answer."""
    first: Table = {}
    last: Table = {}
    for row in source:
        for key, answer in issue((row,)).answers.items():
            first.setdefault(key, answer)
            last[key] = answer
    return Directions(issue(source).answers, first, last)


def inspect_answers(data: Directions, target: Row) -> tuple[Counter[str], set[int]]:
    """Count all positions and the questions both directions answer differently."""
    counts: Counter[str] = Counter()
    correct = set()
    for i in range(2, len(target) - 5):
        key = target[i - 2 : i]
        whole, first, last = (table.get(key) for table in data)
        reference = target[i : i + 6]
        counts["trials"] += 1
        counts["disjoint_trials"] += (i - 2) % 6 == 0
        for name, answer in (("first", first), ("last", last)):
            counts[f"{name}_issued"] += answer is not None
            counts[f"{name}_correct"] += answer == reference
        if whole:
            if whole != first or whole != last:
                raise ValueError("Whole-source agreement must survive each direction")
            counts["whole_issued"] += 1
            if whole == reference:
                correct.add(i)
                counts["disjoint_correct"] += (i - 2) % 6 == 0
        elif first:
            counts["additional_issued"] += 1
            counts["additional_correct"] += first == reference
        if first and last and first != last:
            counts["differ"] += 1
            counts["differ_first_correct"] += first == reference
            counts["differ_last_correct"] += last == reference
    counts["whole_correct"] = len(correct)
    counts["page_correct"] = int(bool(correct))
    return counts, correct


def components(full: set[int], swap: set[int]) -> list[tuple[bool, bool]]:
    """Count one true interval for each side of a connected component of overlapping hits."""
    groups = []
    previous = -6
    for start in sorted(full | swap):
        if start - previous >= 6:
            groups.append((False, False))
        a, b = groups[-1]
        groups[-1] = a or start in full, b or start in swap
        previous = start
    return groups


def question(page: Page, other: Page) -> Counter[str]:
    """Use the same opening and a different tail, without mixing prompt contexts."""
    totals: Counter[str] = Counter(pages=1)
    correct: dict[str, set[int]] = {}
    for name, body in (("full", page.later), ("swap", other.later)):
        result, hits = inspect_answers(directions((page.lead, *body)), page.target)
        correct[name] = hits
        for field, n in result.items():
            totals[f"{name}_{field}"] += n
    a, b = correct["full"], correct["swap"]
    totals["page_" + contrast(len(a), len(b))] += 1
    for x, y in components(a, b):
        totals["passages"] += 1
        totals["full_passages"] += x
        totals["swap_passages"] += y
        totals["shared_passages"] += x and y
    return totals


def compare(data: list[Page]) -> dict[str, Counter[str]]:
    """Use the original two- and three-page controls and screening rule."""
    results: dict[str, Counter[str]] = {"all": Counter(), "screened": Counter()}
    for group in swaps(data):
        screened = all(p.screened for p in group)
        for page, other in zip(group, group[1:] + group[:1], strict=True):
            counts = question(page, other)
            results["all"].update(counts)
            if screened:
                results["screened"].update(counts)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("development", "evaluation"))
    args = parser.parse_args()
    parts = ("calibrate", "dev") if args.phase == "development" else EVALUATION
    results = {
        f"{s}/{c}": compare(pages(folder(DEST, c), s)) for s in parts for c in COHORTS
    }
    print(json.dumps(results, indent=2, sort_keys=True))
