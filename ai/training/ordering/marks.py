"""Explore using a given punctuation mark to align both endpoints of a row."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import islice
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.ordering.orders import END, START, Orders
from ai.training.ordering.run import Scores, audit, inventories, marked, read

if TYPE_CHECKING:
    from collections import Counter

    from ai.training.ordering.orders import Row


def anchors(mark: str) -> tuple[str, str]:
    """Give each endpoint a name specific to the supplied mark."""
    return START + mark, END + mark


def add_endpoints(directory: Path, counts: Counter[Row]) -> None:
    """Count joint placements taking the terminal Mass as known."""
    for row, mark in marked(directory, "train"):
        if mark:
            start, end = anchors(mark)
            for k in range(min(3, len(row) + 1)):
                counts[(start, *row[:k])] += 1
                counts[(*row[len(row) - k :], end)] += 1


def compare(split: str, *, examples: bool) -> None:
    """Keep the interior evidence fixed while splitting the boundary counts."""
    directory = Path("tmp/symbols/books")
    rows = list(read(directory, "train"))
    targets = dict(marked(directory, split))
    bags = {tuple(sorted(row)) for row in targets}
    copies, _ = audit(rows, bags)
    _, _, counts = next(inventories(rows, bags))
    add_endpoints(directory, counts)
    spaces = {n: Orders(n) for n in {len(bag) for bag in bags}}
    stats: dict[tuple[str, str], Scores] = defaultdict(Scores)
    for row, mark in targets.items():
        bag = tuple(sorted(row))
        if bag in copies:
            continue
        space = spaces[len(bag)]
        controls = {
            "direct": (START, END),
            "end": (START, END + mark),
            "start": (START + mark, END),
            "both": anchors(mark),
            "other": anchors("?" if mark == "." else "."),
        }
        for mode, edge in controls.items():
            _, mask = space.rank(bag, counts, normalized=True, anchors=edge)
            stats[(mark, mode)].add(row, space.credit(bag, row, mask))
            if examples:
                prediction = " | ".join(
                    " ".join(r) for r in islice(space.display(bag, mask), 3)
                )
                print(mode, " ".join(row) + mark, "=>", prediction)
    print(
        "mark method N nonempty admitted tied unique_hits credit exact words slots placed"
    )
    for (mark, mode), result in stats.items():
        result.report(mark, mode)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    compare(args.split, examples=args.examples)
