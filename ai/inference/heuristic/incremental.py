"""Incremental Closest Rank with the question order of heuristic.Strategy.

For each Entity, keep its incident differences sorted by (score, index).
Among differences known to be equal, keep only the first incident index.

A strict comparison implies a strict score difference. If scores tie, the
first two representatives with that score form the first unresolved pair
in that group. Otherwise a closest unresolved pair must be adjacent. If
all intervening adjacent pairs were known, transitivity would settle the
endpoints, and any unresolved adjacent pair would have a smaller gap.

For m differences, each new directed comparison can change two closure
rows. This includes comparisons between differences with no shared Entity.
Each changed row costs O(m / word_size) bitset work, at most two sorted
list updates with O(n) shifts, and amortized O(log m) heap overhead.
Storage is O(m²) bits of closure and O(m) entries in the index and heap.
"""

from __future__ import annotations

from bisect import bisect_left
from heapq import heappop, heappush
from itertools import pairwise
from typing import TYPE_CHECKING

from similarity import (
    Closure,
    check_answer,
    differences,
    incident_differences,
    set_bits,
)

if TYPE_CHECKING:
    from similarity import (
        Ask,
        Difference,
        Question,
    )

# Rebuild the heap once it holds this many entries per difference.
MAX_HEAP_RATIO = 8

# A difference in an Entity's row, as (score, index).
type Entry = tuple[int, int]


class _Search:
    """The knowledge so far, and the candidates for the next question."""

    def __init__(self, n: int) -> None:
        incident = incident_differences(n)
        self.differences: list[Difference] = differences(n)
        self.closure: Closure = Closure(len(self.differences))
        self.scores: list[int] = [0] * len(self.differences)
        # Each Entity's differences as a bitmask, and as a row sorted by score.
        self.incident: list[int] = [sum(1 << i for i in row) for row in incident]
        self.rows: list[list[Entry]] = [[(0, i) for i in row] for row in incident]
        # Every adjacent pair in a row is here as (score gap, i, j) with i < j. Entries
        # that no longer describe a valid question are discarded when popped.
        self.heap: list[tuple[int, int, int]] = []
        self._rebuild_heap()

    def next_question(self) -> Question | None:
        """Remove and return the closest unanswered question."""
        while self.heap:
            gap, i, j = heappop(self.heap)
            # Old adjacencies can stay if they still describe a valid question
            # at this gap. Every current winning adjacency is in the heap too.
            if (
                abs(self.scores[i] - self.scores[j]) == gap
                and self.closure.answer(i, j) is None
            ):
                return i, j
        return None

    def record(self, i: int, j: int, answer: int) -> None:
        """Add an answer and update every row it affects."""
        for changed in set_bits(self.closure.record(i, j, answer)):
            self._refresh(changed)
        # Limit stale entries to a constant multiple of the row sizes.
        if len(self.heap) > MAX_HEAP_RATIO * len(self.differences):
            self._rebuild_heap()

    def _refresh(self, i: int) -> None:
        """Move a difference to its new score, or drop it from rows with an equal one."""
        old = (self.scores[i], i)
        new = (self.closure.score(i), i)
        self.scores[i] = new[0]
        equal = self.closure.successors[i] & self.closure.predecessors[i]
        earlier_equal = equal & ((1 << i) - 1)
        for entity in self.differences[i]:
            if earlier_equal & self.incident[entity]:
                self._remove(self.rows[entity], old)
            elif old != new and self._remove(self.rows[entity], old):
                self._insert(self.rows[entity], new)

    def _remove(self, row: list[Entry], entry: Entry) -> bool:
        """Remove an entry and return whether the row contained it."""
        position = bisect_left(row, entry)
        if position == len(row) or row[position] != entry:
            return False
        row.pop(position)
        if 0 < position < len(row):
            self._offer(row[position - 1], row[position])
        return True

    def _insert(self, row: list[Entry], entry: Entry) -> None:
        """Insert an entry and offer it with each of its neighbors."""
        position = bisect_left(row, entry)
        if position > 0:
            self._offer(row[position - 1], entry)
        if position < len(row):
            self._offer(entry, row[position])
        row.insert(position, entry)

    def _offer(self, left: Entry, right: Entry) -> None:
        """Add two adjacent entries to the heap."""
        (low, i), (high, j) = left, right
        heappush(self.heap, (high - low, min(i, j), max(i, j)))

    def _rebuild_heap(self) -> None:
        """Keep only the current adjacent pairs."""
        self.heap.clear()
        for row in self.rows:
            for left, right in pairwise(row):
                self._offer(left, right)


class Strategy:
    """Choose questions incrementally using adjacent score pairs."""

    def __init__(self, n: int) -> None:
        """List the differences for n Entities."""
        self.n: int = n
        self.differences: list[Difference] = differences(n)

    def run(self, ask: Ask) -> tuple[int, list[int]]:
        """Return the number of questions asked and the final Closure.successors."""
        search = _Search(self.n)
        count = 0
        while (question := search.next_question()) is not None:
            i, j = question
            answer = check_answer(ask(self.differences[i], self.differences[j]))
            search.record(i, j, answer)
            count += 1
        return count, search.closure.successors
