"""Recompute support from simple sets, separately from the packed comparisons."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.senses.decide import Evidence, Result

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

type Row = tuple[int, ...]


class Probe(NamedTuple):
    """One encoded request read straight from the file supplied to the scorer."""

    key: int
    prefix: int
    center: int
    omit: int
    mask: int
    context: Row

    def line(self) -> str:
        """Serialize the anonymous question."""
        return " ".join(map(str, (*self[:-1], *self.context)))

    @classmethod
    def read(cls, row: str) -> Probe:
        """Parse the scorer input, preserving all signed positions."""
        key, prefix, center, omit, mask, *values = map(int, row.split())
        return cls(key, prefix, center, omit, mask, tuple(values))


def exact(query: dict[int, int], rows: Iterable[Row]) -> Evidence:
    """Mark every aligned position and every simultaneously aligned pair."""
    singles: set[int] = set()
    pairs: set[tuple[int, int]] = set()
    for row in rows:
        agreed = [i for i, word in query.items() if row[i] == word]
        singles.update(agreed)
        pairs.update(combinations(agreed, 2))
    return Evidence(len(singles), len(pairs))


def anywhere(query: dict[int, int], rows: Iterable[Row]) -> Evidence:
    """On a distance-free comparison require two witnesses for a repeated Mass."""
    singles: set[int] = set()
    pairs: set[tuple[int, int]] = set()
    for row in rows:
        seen = [i for i, word in query.items() if word in row]
        singles.update(seen)
        pairs.update(
            (i, j)
            for i, j in combinations(seen, 2)
            if query[i] != query[j] or row.count(query[i]) >= 2
        )
    return Evidence(len(singles), len(pairs))


def reduce_rows(rows: Sequence[Row], cap: int) -> list[Row]:
    """Retain a midpoint in every equal portion, using Python integer arithmetic."""
    n = len(rows)
    k = min(n, cap)
    return [rows[(2 * i + 1) * n // (2 * k)] for i in range(k)]


def answer(probe: Probe, rows: Sequence[Row]) -> Result:
    """Cross-check every count, even where there is no supporting row."""
    query = {i: word for i, word in enumerate(probe.context) if (probe.mask >> i) & 1}
    kept = [r for r in rows if not probe.omit or probe.omit not in r]
    blank = Evidence(0, 0)
    return Result(
        len(rows),
        len(kept),
        exact(query, rows),
        blank if probe.prefix else exact(query, (r[::-1] for r in rows)),
        blank if probe.prefix else anywhere(query, rows),
        exact(query, kept),
        exact(query, reduce_rows(rows, 4096)),
    )
