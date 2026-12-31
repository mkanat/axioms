"""Construct same-paragraph contrasts without passing their labels to the scorer."""

from __future__ import annotations

import argparse
import subprocess
from itertools import combinations, groupby
from operator import attrgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA, compile_scan
from ai.training.alternates.discovery import distinct
from ai.training.alternates.nominate import MODES
from ai.training.alternates.references import confirmed, independent, targets
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.alternates.references import Identity, Mention
    from ai.training.alternates.terms import Term

type Pair = tuple[int, int]


class Choice(NamedTuple):
    """Two different destinations on one page, with one or both origins elsewhere."""

    positive: int
    negative: int
    anchor: int
    second: int


def pairs(c: Choice) -> Iterator[Pair]:
    """Ask about both alternatives in both possible directions."""
    for u in (c.anchor, c.second):
        if u >= 0:
            for v in (c.positive, c.negative):
                yield min(u, v), max(u, v)


def choices(
    forms: list[Term],
    labels: dict[int, Identity],
    rows: Iterable[Mention],
) -> Iterator[Choice]:
    """Visit every linked paragraph, requiring an independent anchor and disjoint words."""
    by_target = targets(labels)
    for _, group in groupby(rows, key=attrgetter("row")):
        entries = [r for r in group if r.unit in labels]
        for left, right in combinations(entries, 2):
            if left.target == right.target or not distinct(
                forms[left.unit], forms[right.unit]
            ):
                continue
            eligible = [
                [
                    u
                    for u in by_target[ref.target]
                    if left.page not in labels[u].pages
                    and distinct(forms[u], forms[left.unit])
                    and distinct(forms[u], forms[right.unit])
                ]
                for ref in (left, right)
            ]
            for a in eligible[0]:
                yield Choice(left.unit, right.unit, a, -1)
                for b in eligible[1]:
                    if distinct(forms[a], forms[b]) and labels[a].pages.isdisjoint(
                        labels[b].pages
                    ):
                        yield (
                            Choice(left.unit, right.unit, a, b)
                            if a < b
                            else Choice(right.unit, left.unit, b, a)
                        )
            for b in eligible[1]:
                yield Choice(right.unit, left.unit, b, -1)


def load(split: str) -> Iterator[Choice]:
    """Read the evaluation key separately from the numeric questions."""
    with (DATA / f"{split}.choices").open(encoding="ascii") as f:
        for line in f:
            yield Choice(*map(int, line.split()))


def collect(split: str) -> None:
    """Deduplicate repeated wordings and strip every destination before scoring."""
    forms = registry()
    labels = confirmed(split)
    items = set(choices(forms, labels, independent(split)))
    questions = {
        pair for c in items for pair in combinations(sorted(u for u in c if u >= 0), 2)
    }
    print(
        split,
        len(items),
        "choices",
        sum(c.second >= 0 for c in items),
        "with two origins",
        len(questions),
        "pairs",
        flush=True,
    )
    with (DATA / f"{split}.choices").open("w", encoding="ascii") as out:
        for c in sorted(items):
            print(*c, file=out)
    with (DATA / f"{split}.pairs").open("w", encoding="ascii") as query:
        for u, v in sorted(questions):
            print(u, v, file=query)


def compare(split: str) -> None:
    """Inspect the specified training-table cells without revealing the task."""
    exe = compile_scan("compare")
    for window in MODES:
        subprocess.run(
            [exe, DATA, window, DATA / f"{split}.pairs", DATA / f"{split}.{window}"],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    s = parser.parse_args().split
    collect(s)
    compare(s)
