"""Replay sampled donor replies directly from training and visible openings."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.meaning.placement.outcomes import events
from ai.training.prose.opening.interior.meaning.placement.run import FOLDER, records
from ai.training.prose.opening.interior.meaning.run import FOLDER as OLD
from ai.training.prose.opening.interior.resolve.run import pad
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Matrix, Text, numbers

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.opening.interior.meaning.placement.run import Offers


class Inspection:
    """Use the independent Python format reader and direct physical addresses."""

    def __init__(self, root: Path, opening: Path, split: str) -> None:
        """Keep all training lookups independent of the label parser."""
        self.matrix = Matrix(opening)
        self.ties = numbers(opening / f"{split}.ties")
        self.i = 0
        self.target = Text(root / "prose" / split)
        self.train = Text(root / "links" / "index")

    def examine(self, v: Offers) -> int:
        """Check all physical sites, including those lacking labels or returning X."""
        while self.ties[self.i] < v.number:
            self.i += 2 + self.ties[self.i + 1]
        pos = self.i
        self.i += 2 + self.ties[pos + 1]
        if self.ties[pos] != v.number or self.ties[pos + 2 : self.i] != v.sites:
            raise ValueError("Different original sites")
        x = tuple(self.target.row(v.row, v.width))
        for site in v.sites:
            raw = self.matrix.site(site).answer(self.train, x, v.width)
            if v.words(site) != pad(raw):
                raise ValueError("Different original words")
        return len(v.sites)


def run(split: str) -> None:
    """Inspect regular positions and the first twelve ambiguous cases of each type."""
    root, opening, _ = directories("full")
    check = Inspection(root, opening, split)
    count: Counter[str] = Counter()
    jobs: set[int] = set()
    for group in events(OLD / f"{split}.labels"):
        if count[group.relation] < 12:
            jobs.add(group.q.number)
            count[group.relation] += 1
        if sum(count.values()) == 96:
            break
    n = m = 0
    for i, v in enumerate(records(FOLDER / f"{split}.offers")):
        if i % 997 == 0 or v.number in jobs:
            jobs.discard(v.number)
            n += 1
            m += check.examine(v)
    if jobs:
        raise ValueError("Missing openings")
    print(split, n, "openings", m, "proposals checked")
    for key in sorted(count):
        print(key, count[key])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
