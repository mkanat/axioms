"""Infer individual Similarity answers using one merge sort per Entity.

The compact result ranks[a][b] is the local rank of AB at A. Compare
ranks[a][b] and ranks[a][c] to answer the question about A, B and C.
Ranks at different Entities are not on a common scale.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from similarity import (
    Closure,
    check_answer,
    check_entity_count,
    compare,
    differences,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from similarity import (
        Ask,
        Difference,
    )

# Before asking, look for the answer nowhere, in two finished rows, or in the closure
# of all previous answers.
type Reuse = Literal["none", "bridge", "closure"]

# The rank of an Entity in its own row, and of every Entity in an unfinished row.
UNRANKED = -1


def sort_groups(
    items: list[int], compare_items: Callable[[int, int], int]
) -> list[list[int]]:
    """Sort into ordered groups of ties. Merge two equal groups in one step."""
    if len(items) == 1:
        return [items]
    mid = len(items) // 2
    left = sort_groups(items[:mid], compare_items)
    right = sort_groups(items[mid:], compare_items)
    result: list[list[int]] = []
    i = j = 0
    while i < len(left) and j < len(right):
        answer = compare_items(left[i][0], right[j][0])
        if answer < 0:
            result.append(left[i])
            i += 1
        elif answer > 0:
            result.append(right[j])
            j += 1
        else:
            result.append(left[i] + right[j])
            i += 1
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


class _RowSorter:
    """Sorts one Entity's row at a time, in order, reusing earlier answers."""

    def __init__(self, n: int, ask: Ask, reuse: Reuse) -> None:
        self.n: int = n
        self.ask: Ask = ask
        self.reuse: Reuse = reuse
        self.count: int = 0
        self.ranks: list[list[int]] = [[UNRANKED] * n for _ in range(n)]
        # These stay empty unless needed, since the closure takes far more memory.
        self.index: dict[Difference, int] = {}
        if reuse == "closure":
            self.index = {difference: i for i, difference in enumerate(differences(n))}
        self.closure: Closure = Closure(len(self.index))

    def sort_row(self, a: int) -> None:
        """Rank every other Entity by its Similarity to A."""
        others = [b for b in range(self.n) if b != a]
        groups = sort_groups(others, lambda b, c: self._answer(a, b, c))
        for rank, group in enumerate(groups):
            for b in group:
                self.ranks[a][b] = rank

    def _answer(self, a: int, b: int, c: int) -> int:
        """Compare AB to AC, asking only if the answer can't be inferred."""
        if self.reuse == "bridge":
            inferred = self._bridge(a, b, c)
            if inferred is not None:
                return inferred
        ab = (a, b) if a < b else (b, a)
        ac = (a, c) if a < c else (c, a)
        if self.reuse == "closure":
            i, j = self.index[ab], self.index[ac]
            inferred = self.closure.answer(i, j)
            if inferred is not None:
                return inferred
            answer = self._ask(ab, ac)
            self.closure.record(i, j, answer)
            return answer
        return self._ask(ab, ac)

    def _ask(self, first: Difference, second: Difference) -> int:
        """Ask one question and count it."""
        self.count += 1
        return check_answer(self.ask(first, second))

    def _bridge(self, a: int, b: int, c: int) -> int | None:
        """Compare AB to AC via BC, if the rows of B and C are both finished."""
        if b > a or c > a:
            return None
        row_b, row_c = self.ranks[b], self.ranks[c]
        ab_to_bc = compare(row_b[a], row_b[c])
        bc_to_ac = compare(row_c[b], row_c[a])
        # Opposite strict answers say nothing about AB and AC.
        if ab_to_bc * bc_to_ac < 0:
            return None
        return ab_to_bc or bc_to_ac


def infer(n: int, ask: Ask, *, reuse: Reuse = "bridge") -> tuple[int, list[list[int]]]:
    """Return the number of questions asked and the local ranks."""
    check_entity_count(n)
    sorter = _RowSorter(n, ask, reuse)
    for a in range(n):
        sorter.sort_row(a)
    return sorter.count, sorter.ranks
