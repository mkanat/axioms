"""Reproduce the six aligned rows in Part III of Similarity from Symbols."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

ROWS = (
    "The brown fox jumped over the low wall .",
    "The cat jumped onto the wall .",
    "The boy jumped into the cold water .",
    "The frog jumped into the water .",
    "A horse jumped over the wooden fence .",
    "The little dog jumped over the fence .",
)
OPTIONS = ("cold", "water", "wooden", "into")
type Matrix = dict[tuple[str, str], set[int]]


def observe(rows: Iterable[str]) -> Matrix:
    """M(A, B) includes zero and all distinct occurrences of the same Mass."""
    cells: Matrix = defaultdict(set)
    for row in rows:
        words = row.split()
        for i, word in enumerate(words):
            for j, origin in enumerate(words):
                cells[(word, origin)].add(i - j)
    return dict(cells)


def candidates(matrix: Matrix, requirements: dict[str, int]) -> list[str]:
    """Require every signed position in the query to have been witnessed."""
    return [
        word
        for word in OPTIONS
        if all(
            d in matrix.get((word, origin), set()) for origin, d in requirements.items()
        )
    ]


def main() -> None:
    """Print successive constraints and the cost of discarding original case."""
    matrix = observe(ROWS)
    folded = observe(row.casefold() for row in ROWS)
    if not all(
        {-x for x in offsets} == matrix[(b, a)] for (a, b), offsets in matrix.items()
    ):
        raise ValueError("Signed reversal violated")
    for word in ("low", "cold", "wooden", "wall", "water", "fence"):
        print(
            word, *(sorted(matrix[(word, origin)]) for origin in ("jumped", "the", "."))
        )
    print("the relative to the, folded:", sorted(folded[("the", "the")]))
    constraints: dict[str, int] = {}
    for origin, offset, expected in (
        ("jumped", 3, ["cold", "water", "wooden"]),
        ("the", 1, ["cold", "water", "wooden"]),
        (".", -2, ["cold", "wooden"]),
        ("fence", -1, ["wooden"]),
        ("horse", 4, ["wooden"]),
    ):
        constraints[origin] = offset
        actual = candidates(matrix, constraints)
        print(origin, offset, actual)
        if actual != expected:
            raise ValueError(f"Unexpected aligned candidates at {origin}")
    print(
        "without the wooden fence row:",
        candidates(observe((*ROWS[:4], ROWS[5])), constraints),
    )


if __name__ == "__main__":
    main()
