"""Definitions shared by the strategies for choosing Similarity questions.

Entities are numbered from zero. A difference is a pair of Entities, smaller number
first. Differences are often identified by their index in lexicographic order.

Every answer is -1, 0 or 1, meaning that the first difference is smaller than, equal
to or larger than the second.
"""

from __future__ import annotations

from collections.abc import Callable
from itertools import combinations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from random import Random

MIN_ENTITIES = 2

type Difference = tuple[int, int]
# Indices of two differences that share an Entity, smaller index first.
type Question = tuple[int, int]
type Ask = Callable[[Difference, Difference], int]


def check_entity_count(n: int) -> None:
    """Reject universes too small to contain a difference."""
    if n < MIN_ENTITIES:
        raise ValueError("Expected at least two Entities")


def differences(n: int) -> list[Difference]:
    """Return every difference in lexicographic order."""
    check_entity_count(n)
    return list(combinations(range(n), 2))


def incident_differences(n: int) -> list[list[int]]:
    """Return, for each Entity, the indices of the differences that involve it."""
    incident: list[list[int]] = [[] for _ in range(n)]
    for i, (a, b) in enumerate(differences(n)):
        incident[a].append(i)
        incident[b].append(i)
    return incident


def questions(n: int) -> list[Question]:
    """Return every individual Similarity question in lexicographic order."""
    return sorted(
        question for row in incident_differences(n) for question in combinations(row, 2)
    )


def compare(first: int, second: int) -> int:
    """Return the answer implied by two numerical ranks."""
    return (first > second) - (first < second)


def check_answer(answer: int) -> int:
    """Return the answer, rejecting anything but -1, 0 and 1."""
    if answer not in {-1, 0, 1}:
        raise ValueError("Expected -1, 0 or 1")
    return answer


def random_ranks(rng: Random, size: int, levels: int | None) -> list[int]:
    """Draw distinct ranks, or independent ranks from a number of levels."""
    if levels:
        return [rng.randrange(levels) for _ in range(size)]
    return rng.sample(range(size), size)


def set_bits(mask: int) -> Iterator[int]:
    """Yield the index of each set bit, lowest first."""
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


class Closure:
    """Every comparison between differences implied by the answers so far.

    Bit j of successors[i] means difference i is known to be at most difference j.
    Bit j of predecessors[i] means the reverse. Every difference is its own successor
    and predecessor. Equal differences are successors of each other.
    """

    def __init__(self, size: int) -> None:
        """Start with no knowledge about this many differences."""
        self.successors: list[int] = [1 << i for i in range(size)]
        self.predecessors: list[int] = self.successors.copy()

    def copy(self) -> Closure:
        """Return an independent copy."""
        duplicate = Closure(0)
        duplicate.successors = self.successors.copy()
        duplicate.predecessors = self.predecessors.copy()
        return duplicate

    def answer(self, i: int, j: int) -> int | None:
        """Return the known answer comparing differences i and j, if any."""
        at_most = self.successors[i] >> j & 1
        at_least = self.predecessors[i] >> j & 1
        return at_least - at_most if at_most or at_least else None

    def score(self, i: int) -> int:
        """Count the known larger differences minus the known smaller ones."""
        return self.successors[i].bit_count() - self.predecessors[i].bit_count()

    def record(self, i: int, j: int, answer: int) -> int:
        """Add an answer. Return a bitmask of the differences with new knowledge."""
        changed = 0
        if answer <= 0:
            changed |= self._add_at_most(i, j)
        if answer >= 0:
            changed |= self._add_at_most(j, i)
        return changed

    def _add_at_most(self, i: int, j: int) -> int:
        """Record that i is at most j. Return the differences whose masks changed."""
        predecessors, successors = self.predecessors[i], self.successors[j]
        # A predecessor of i that already precedes j precedes every successor of j.
        # The same holds in reverse for the successors of j.
        gain_successors = predecessors & ~self.predecessors[j]
        gain_predecessors = successors & ~self.successors[i]
        for k in set_bits(gain_successors):
            self.successors[k] |= successors
        for k in set_bits(gain_predecessors):
            self.predecessors[k] |= predecessors
        return gain_successors | gain_predecessors


def verify_successors(
    successors: Sequence[int], ranks: Sequence[int], asked: Iterable[Question]
) -> None:
    """Check the final closure against the true ranks for each of the questions."""
    for i, j in asked:
        for first, second in ((i, j), (j, i)):
            inferred = bool(successors[first] >> second & 1)
            if inferred != (ranks[first] <= ranks[second]):
                raise ValueError(f"Wrong comparison at {first}, {second}")
