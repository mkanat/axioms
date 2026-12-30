"""Write word records and reference components for the fact selection study."""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

from ai.inference.experiments.algorithms.cases import words


def prepare(path: Path) -> None:
    """Find all Entities sharing decisions via traversal on the original inputs."""
    rows = words(path)
    adjacent: defaultdict[int, set[int]] = defaultdict(set)
    for a, b, c, _ in rows:
        adjacent[a].update((b, c))
        adjacent[b].add(a)
        adjacent[c].add(a)
    components: dict[int, int] = {}
    count = 0
    for start in sorted(adjacent):
        if start in components:
            continue
        pending = [start]
        while pending:
            current = pending.pop()
            if current not in components:
                components[current] = count
                pending.extend(adjacent[current])
        count += 1
    members = Counter(components.values())
    facts = Counter(components[a] for a, _, _, _ in rows)
    runs = Counter(g for g, _ in groupby(components[a] for a, _, _, _ in rows))
    print(
        "entities, decisions, runs",
        sorted((members[g], facts[g], runs[g]) for g in members),
        file=sys.stderr,
    )
    print(*[components[i] for i in range(len(components))])
    for a, b, c, _ in rows:
        print(a, b, c)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
