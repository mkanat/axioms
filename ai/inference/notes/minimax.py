"""Compute how many questions guarantee every answer, starting from no knowledge.

The search considers only strict answers. Ties never increase the guarantee.
"""

from __future__ import annotations

from functools import cache

from questions import differences, questions

MAX_ENTITIES = 4

# Bit j of the mask at index i means difference i is known to be smaller than j.
# The masks are always transitively closed.
type Order = tuple[int, ...]


def is_smaller(order: Order, i: int, j: int) -> bool:
    """Return whether difference i is known to be smaller than difference j."""
    return bool(order[i] >> j & 1)


def with_smaller(order: Order, i: int, j: int) -> Order:
    """Add that difference i is smaller than difference j, and all it implies."""
    gained = order[j] | 1 << j
    return tuple(
        larger | gained if k == i or is_smaller(order, k, i) else larger
        for k, larger in enumerate(order)
    )


def guaranteed_questions(n: int) -> int:
    """Return the worst-case number of questions under the best strategy."""
    all_questions = questions(n)

    @cache
    def remaining(order: Order) -> int:
        """Return the guarantee when starting from this strict partial order."""
        return min(
            (
                1
                + max(
                    remaining(with_smaller(order, i, j)),
                    remaining(with_smaller(order, j, i)),
                )
                for i, j in all_questions
                if not (is_smaller(order, i, j) or is_smaller(order, j, i))
            ),
            default=0,
        )

    return remaining((0,) * len(differences(n)))


def main() -> None:
    """Print the guarantee for each number of Entities."""
    for n in range(2, MAX_ENTITIES + 1):
        print(n, guaranteed_questions(n))


if __name__ == "__main__":
    main()
