"""Prepare the small reference case for the million-Entity capacity check."""

from __future__ import annotations

import sys
from pathlib import Path
from random import Random

from ai.inference.experiments.algorithms.cases import implications, words
from ai.inference.experiments.algorithms.chains import Search


def prepare(path: Path) -> None:
    """Print one word record and 3,000 questions with independent answer masks."""
    rows = words(path)
    graph = Search(rows)
    rng = Random(184711)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Reproducible sample.
    labels = sorted({v for p, a, b, _ in rows for v in (p, a, b)})
    if labels != list(range(6119)) or len(rows) != 34691:
        raise ValueError("Unexpected word record")
    for row in rows:
        print(*row)
    peers: dict[int, set[int]] = {}
    for p, a, b, _ in rows:
        peers.setdefault(p, set()).update((a, b))
    subjects = [p for p in sorted(peers) if len(peers[p]) >= 2]
    queries = [(p, a, b) for p, a, b, _ in rng.sample(implications(rows), 1000)]
    queries.extend((p, a, b) for p, a, b, _ in rng.sample(rows, 1000))
    for _ in range(1000):
        p = rng.choice(subjects)
        a, b = rng.sample(sorted(peers[p]), 2)
        queries.append((p, a, b))
    rng.shuffle(queries)
    for p, first, second in queries:
        a, b = (second, first) if rng.randrange(2) else (first, second)
        print(p, a, b, sum(1 << (v + 1) for v in graph.answer(p, a, b)))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
