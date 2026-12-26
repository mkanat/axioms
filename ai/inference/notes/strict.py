"""Count the answer sheets with no ties, and the questions needed to tell them apart.

For each number of Entities, print the number of strict answer sheets and the
information lower bound on questions, which is the base-2 logarithm rounded up.
"""

from __future__ import annotations

from functools import cache

from questions import differences

MAX_ENTITIES = 6


def count_strict_sheets(n: int) -> int:
    """Count acyclic orientations of the graph joining differences that share an Entity.

    Sets of differences are bitmasks. Every acyclic orientation has at least one source,
    and its sources are pairwise disjoint pairs of Entities. Inclusion-exclusion over the
    nonempty sets of possible sources counts each orientation once.
    """
    pairs = differences(n)
    disjoint = [
        sum(1 << j for j, other in enumerate(pairs) if set(pair).isdisjoint(other))
        for pair in pairs
    ]

    @cache
    def count(remaining: int) -> int:
        """Count orientations of the graph restricted to the remaining differences."""
        return count_with_sources(remaining, remaining) if remaining else 1

    def count_with_sources(candidates: int, remaining: int) -> int:
        """Sum with alternating signs over nonempty source sets among the candidates."""
        total = 0
        while candidates:
            source = candidates & -candidates
            candidates -= source
            rest = remaining - source
            compatible = candidates & disjoint[source.bit_length() - 1]
            total += count(rest) - count_with_sources(compatible, rest)
        return total

    return count((1 << len(pairs)) - 1)


def main() -> None:
    """Print the count and lower bound for each number of Entities."""
    for n in range(2, MAX_ENTITIES + 1):
        sheets = count_strict_sheets(n)
        print(n, sheets, (sheets - 1).bit_length())


if __name__ == "__main__":
    main()
