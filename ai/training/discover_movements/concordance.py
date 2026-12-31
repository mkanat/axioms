"""Direct positional evidence for proposals, using no inferred movements."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.discover_movements.mine import DATA

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.discover_movements.mine import Words

START = "\0s"
END = "\0e"


def adjacent(words: Words) -> Iterator[tuple[str, str]]:
    """Include positions relative to the start and end of each whole row."""
    return pairwise((START, *words, END))


class Pairs:
    """Use *all* English observations of each requested pair from training."""

    def __init__(self, rows: Iterable[Words]) -> None:
        """Only keep the queries needed in the following comparisons."""
        self.queries: dict[str, dict[str, Counter[int]]] = {}
        self.values: dict[tuple[str, str], Fraction] = {}
        for row in rows:
            for x, y in adjacent(row):
                self.queries.setdefault(x, {}).setdefault(y, Counter())

    def observe(self, words: Words) -> None:
        """Observe positive offsets once for every ordered pair of occurrences."""
        line = (START, *words, END)
        for i, x in enumerate(line):
            links = self.queries.get(x)
            if links:
                for j, y in enumerate(line[i + 1 :], 1):
                    if y in links:
                        links[y][j] += 1

    def read(self) -> None:
        """Measure the height of the +1 column relative to the peak to the right."""
        with (DATA / "train.txt").open(encoding="utf-8") as text:
            for line in text:
                self.observe(tuple(line.casefold().split()))

    def score(self, words: Words) -> Fraction:
        """Sum the positional support at each join in the proposed row."""
        value = Fraction()
        for x, y in adjacent(words):
            key = x, y
            weight = self.values.get(key)
            if weight is None:
                counts = self.queries[x][y]
                weight = Fraction(counts[1], max(counts.values(), default=1))
                self.values[key] = weight
            value += weight
        return value


def masks(line: Words) -> Iterator[Words]:
    """Leave each single position unconstrained in turn."""
    for j in range(len(line)):
        yield (*line[:j], "", *line[j + 1 :])


def distant(rows: Iterable[Words]) -> set[Words]:
    """Exclude complete stretches and whole rows within one changed position."""
    index = Index(DATA / "index")
    items = {w for w in rows if not index.contains(index.encode(w))}
    probes = {q for w in items for q in masks(w)}
    with (DATA / "train.txt").open(encoding="utf-8") as stream:
        for line in stream:
            probes.difference_update(masks(tuple(line.casefold().split())))
    return {w for w in items if all(key in probes for key in masks(w))}
