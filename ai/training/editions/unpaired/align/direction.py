"""Check sensitivity to placing the editions on opposite sides during discovery."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.unpaired.align.recheck import projected, verify
from ai.training.editions.unpaired.align.run import CORE
from ai.training.editions.unpaired.controls import Inventories
from ai.training.editions.unpaired.recovery import Adjudicator
from ai.training.editions.unpaired.references import Truth

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.editions.unpaired.controls import Slot

LEARNED = {"first": "edge", "second": "again", "third": "third"}


class Direction(NamedTuple):
    """Pair choices, altered paths and new word inventories in the two runs."""

    pair: str
    stage: str
    both: int
    paths_changed: int
    main_only: int
    exchanged_only: int
    both_correct: int
    paths_changed_correct: int
    main_only_correct: int
    exchanged_only_correct: int
    links_both: int
    links_main_only: int
    links_exchanged_only: int


def compare(
    pair: str, stage: str, main: Path, exchanged: Path, correct: Callable[[Slot], bool]
) -> Direction:
    """Transpose the exchanged alignments and the word links learned from them."""
    a = {(i, j): p for i, j, p in associations(main / f"{stage}.rows")}
    b = {
        (i, j): tuple((u, v) for v, u in p)
        for j, i, p in associations(exchanged / f"{stage}.rows")
    }
    both, first, other = a.keys() & b.keys(), a.keys() - b.keys(), b.keys() - a.keys()
    changed = {k for k in both if a[k] != b[k]}
    name = LEARNED[stage] + ".words"
    x = read(main / name)
    y = {(u, v) for v, u in read(exchanged / name)}
    return Direction(
        pair,
        stage,
        len(both),
        len(changed),
        len(first),
        len(other),
        sum(map(correct, both)),
        sum(map(correct, changed)),
        sum(map(correct, first)),
        sum(map(correct, other)),
        len(x & y),
        len(x - y),
        len(y - x),
    )


def results(pair: str, cohort: Path, exchanged: Path) -> Iterator[Direction]:
    """Check the text inventories on both sides before opening the address keys."""
    data = Inventories.open(cohort)
    main = cohort / "align"
    for path, inventories in ((main, data), (exchanged, data.swap())):
        projected(inventories, path)
        for name in CORE:
            verify(inventories, path, name)
    auth = Adjudicator(data, Truth.restore(pair, data))
    for stage in CORE:
        yield compare(pair, stage, main, exchanged, auth.correct)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", choices=("bbe-ylt", "one-two"))
    parser.add_argument("cohort", type=Path)
    parser.add_argument("exchanged", type=Path)
    args = parser.parse_args()
    print(*Direction._fields, sep="\t")
    for record in results(args.pair, args.cohort, args.exchanged):
        print(*record, sep="\t")
