"""Condition signed position matrices on a common occurrence of the center."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

type Row = tuple[str, ...]
type Site = tuple[Row, int]
type Counts = list[int]

OFFSETS = (-2, -1, 1, 2)
DEPTHS = range(2, len(OFFSETS) + 2)
LIMIT = 1 << len(OFFSETS)
MASKS = {
    depth: tuple(m for m in range(1, LIMIT) if m.bit_count() == depth - 1)
    for depth in DEPTHS
}

PARENTS = {
    mask: tuple(mask ^ bit for bit in MASKS[2] if mask & bit)
    for mask in range(1, LIMIT)
}


@dataclass(slots=True)
class Work:
    """Accumulate query work across both candidates, including empty cells."""

    probes: int = 0
    smaller: int = 0
    hits: int = 0
    witnesses: int = 0
    held_hits: int = 0
    held_missing: int = 0
    rival_missing: int = 0

    def projections(self, depth: int, held: Counts, rival: Counts) -> None:
        """Count unwitnessed cells despite witnesses for every immediate projection."""
        for mask in MASKS[depth]:
            self.held_hits += held[mask] > 0
            if depth > 2:
                parents = PARENTS[mask]
                if not held[mask] and all(held[m] for m in parents):
                    self.held_missing += 1
                if not rival[mask] and all(rival[m] for m in parents):
                    self.rival_missing += 1


class Matrix:
    """One center Mass, with cells indexed by origin Mass and signed offset."""

    def __init__(self, sites: list[Site]) -> None:
        """Row index pairs identify occurrences. Repeated rows retain multiplicity."""
        self.cells: dict[tuple[int, str], set[int]] = defaultdict(set)
        for occurrence, (row, i) in enumerate(sites):
            for offset in OFFSETS:
                j = i + offset
                if 0 <= j < len(row):
                    self.cells[(offset, row[j])].add(occurrence)

    def counts(self, origins: Row, work: dict[int, Work]) -> Counts:
        """Read only the requested submatrices. A bit names a column, not a Mass."""
        columns = [self.cells.get(key) for key in zip(OFFSETS, origins, strict=True)]
        result = [0] * LIMIT

        def visit(start: int, mask: int, parent: set[int] | None) -> None:
            """Each child is a matrix restricted to the current cell's occurrences."""
            cost = work[mask.bit_count() + 2]
            for j in range(start, len(columns)):
                cost.probes += 1
                cell = columns[j]
                if not cell:
                    continue
                if parent is not None:
                    cost.smaller += min(len(parent), len(cell))
                    cell = parent & cell
                    if not cell:
                        continue
                child = mask | (1 << j)
                result[child] = len(cell)
                cost.hits += 1
                cost.witnesses += len(cell)
                if j + 1 < len(columns):
                    visit(j + 1, child, cell)

        visit(0, 0, None)
        return result


def inspect(rows: Iterable[Row], center: str, origins: Row) -> Counts:
    """Direct oracle. Test every subset separately against literal row positions."""
    result = [0] * LIMIT
    for row in rows:
        for i, mass in enumerate(row):
            if mass == center:
                for mask in range(1, LIMIT):
                    if all(
                        0 <= i + offset < len(row) and row[i + offset] == origins[j]
                        for j, offset in enumerate(OFFSETS)
                        if mask & (1 << j)
                    ):
                        result[mask] += 1
    return result


def scores(counts: Counts) -> list[tuple[int, int]]:
    """Return distinct supported subsets and their combined multiplicity."""
    result = []
    for masks in MASKS.values():
        values = [counts[m] for m in masks]
        result.append((sum(v > 0 for v in values), sum(values)))
    return result


def decisions(left: Counts, right: Counts, *, use_counts: bool) -> list[int]:
    """Return +1 for left, -1 for right, zero for an unresolved tie."""
    previous = 0
    result = []
    for a, b in zip(scores(left), scores(right), strict=True):
        if a[0] != b[0] or (use_counts and a != b):
            previous = 1 if a > b else -1
        result.append(previous)
    return result
