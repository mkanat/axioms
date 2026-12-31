"""Post hoc train-only check of the opportunities for synchronized shifts."""

from __future__ import annotations

import json
from collections import Counter
from itertools import combinations, product

from ai.training.allpairs.closure.run import groups, layers, pair, units


def main() -> None:
    """Count pairs for which a final cross-row step is even possible."""
    counts: Counter[str] = Counter()
    for rows in units():
        seeds = {(x, x) for row in rows for x in row}
        possible = {
            pair(x, y)
            for left, right in combinations(rows, 2)
            for x, y in product(left, right)
        } - seeds
        index = groups(rows)
        productive = (
            set().union(*(columns for bundle in index.values() for columns in bundle))
            - seeds
        )
        reached = set().union(*layers(seeds, index))
        counts["distinct_rows"] += len(possible)
        counts["productive"] += len(productive)
        counts["reached"] += len(reached)
        counts["all_productive_reached"] += int(productive == reached)
    print(json.dumps(counts, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
