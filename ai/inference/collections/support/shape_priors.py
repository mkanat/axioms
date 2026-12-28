"""Verify the one-answer shape cases after two or three individual answers."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, permutations
from typing import TYPE_CHECKING

from .four_costs import EDGES, all_orders
from .three_known import (
    cases,
    feasible,
    matches,
    squared_lengths,
)

if TYPE_CHECKING:
    from .three_known import (
        Facts,
        Row,
    )

EQUATIONS = tuple(
    squared_lengths((a, b, c, d))
    for relation in ((-2, -1, 1, 2), (-2, 0, 1, 1))
    for a, b, c, d in sorted(set(permutations(relation)))
)


def pins_shape(facts: Facts, lengths: tuple[Row, ...]) -> bool:
    """Test consistency and two independent ties on the normalized Gram disk."""
    normals = [
        (lengths[i][1] - lengths[j][1], lengths[i][2] - lengths[j][2])
        for i, j, sign in facts
        if not sign
    ]
    independent = any(a * d != b * c for (a, b), (c, d) in combinations(normals, 2))
    return independent and feasible(lengths, facts)


def one_more(facts: Facts) -> bool:
    """Apply the rule for two or three given individual answers."""
    tied = [(i, j) for i, j, sign in facts if not sign]
    alternatives = {frozenset(EDGES[i]) ^ frozenset(EDGES[j]) for i, j in tied}
    if len(alternatives) < 2:
        return False
    # The only connected four-edge tie class on a four-cycle is the exception.
    edges = {e for pair in tied for e in pair}
    cycle = (
        len(tied) == 3
        and len(edges) == 4
        and all(sum(vertex in EDGES[e] for e in edges) == 2 for vertex in range(4))
    )
    return not cycle


def main() -> None:
    """Verify the positive cases and give the counts for all consistent starts."""
    orders = sorted(all_orders())
    total: Counter[tuple[int, int, int]] = Counter()
    for n in (2, 3):
        classes = cases(n)
        for facts, count in sorted(classes.items()):
            if not any(matches(order, facts) for order in orders):
                continue
            has_witness = any(pins_shape(facts, lengths) for lengths in EQUATIONS)
            if one_more(facts) != has_witness:
                raise ValueError("Missing witness or unexpected exception", facts)
            ties = sum(sign == 0 for _, _, sign in facts)
            total[(n, ties, 1 if has_witness else 2)] += count
    for n in (2, 3):
        for ties in range(n + 1):
            print(n, "answers,", ties, "ties", total[(n, ties, 1)], total[(n, ties, 2)])


if __name__ == "__main__":
    main()
