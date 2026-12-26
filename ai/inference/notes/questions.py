"""The individual Similarity questions about n Entities.

A difference is a pair of Entities. An individual Similarity question compares two
differences that share an Entity, so each question is a pair of indices into the list
of differences.
"""

from __future__ import annotations

from itertools import combinations


def differences(n: int) -> list[tuple[int, int]]:
    """Return every pair of Entities in lexicographic order."""
    return list(combinations(range(n), 2))


def questions(n: int) -> list[tuple[int, int]]:
    """Return the indices of every two differences that share an Entity."""
    return [
        (i, j)
        for (i, first), (j, second) in combinations(enumerate(differences(n)), 2)
        if not set(first).isdisjoint(second)
    ]
