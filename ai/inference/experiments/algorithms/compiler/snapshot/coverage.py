"""Count forced individual questions and distance components on the word data."""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import cases

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.chains import Pair


def count(path: Path) -> None:
    """Compare all observed alternatives for each subject, ignoring orientation."""
    rows = cases.words(path)
    neighbors: dict[int, set[int]] = defaultdict(set)
    edges: dict[Pair, set[Pair]] = defaultdict(set)
    paths: dict[Pair, set[Pair]] = defaultdict(set)
    for p, a, b, choice in rows:
        for x in (a, b):
            neighbors[p].add(x)
            neighbors[x].add(p)
        left = (min(p, a), max(p, a))
        right = (min(p, b), max(p, b))
        edges[left].add(right)
        edges[right].add(left)
        if choice <= 0:
            paths[left].add(right)
        if choice >= 0:
            paths[right].add(left)
    n = len(neighbors)
    missing = comb(n, 2) - len(edges)
    components = _components(edges)
    print(
        "Entities, observed, missing, components, lower bound on additional decisions",
        n,
        len(edges),
        missing,
        components,
        missing + components - 1,
    )
    _questions(neighbors, paths)


def _components(edges: dict[Pair, set[Pair]]) -> int:
    unseen = set(edges)
    components = 0
    while unseen:
        pending = [unseen.pop()]
        components += 1
        while pending:
            for pair in edges[pending.pop()]:
                if pair in unseen:
                    pending.append(pair)
                    unseen.remove(pair)
    return components


def _questions(neighbors: dict[int, set[int]], graph: dict[Pair, set[Pair]]) -> None:
    n = len(neighbors)
    counts: Counter[str] = Counter()
    complete = 0
    for p, peers in neighbors.items():
        # Cache one traversal from every distance incident to this subject.
        pairs = [(min(p, a), max(p, a)) for a in peers]
        paths: dict[Pair, set[Pair]] = {}
        for start in pairs:
            reached = {start}
            pending = [start]
            while pending:
                for target in graph.get(pending.pop(), ()):
                    if target not in reached:
                        reached.add(target)
                        pending.append(target)
            paths[start] = reached
        forced = 0
        for i, a in enumerate(pairs):
            for b in pairs[:i]:
                k = (a in paths[b]) + (b in paths[a])
                counts[("open", "strict", "tie")[k]] += 1
                forced += bool(k)
        complete += forced == comb(n - 1, 2)
    print(
        counts,
        "complete subjects",
        complete,
        "forced",
        counts["strict"] + counts["tie"],
        "total",
        n * comb(n - 1, 2),
    )


if __name__ == "__main__":
    count(Path(sys.argv[1]))
