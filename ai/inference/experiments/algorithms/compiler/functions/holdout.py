"""Measure agreement on word decisions excluded from the completion."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
from random import Random

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.compiler.functions import generate


def holdout(path: Path) -> None:
    """Keep all judgments by any one subject together in five disjoint folds."""
    rows = cases.words(path)
    n = 1 + max(max(p, a, b) for p, a, b, _ in rows)
    subjects = sorted({p for p, _, _, _ in rows})
    Random(612).shuffle(subjects)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Reproducible split.
    counts: Counter[tuple[int, int]] = Counter()
    for i in range(5):
        test = set(subjects[i::5])
        known = generate.levels([row for row in rows if row[0] not in test])
        ranks, _ = generate.complete(n, known)
        correct = total = 0
        for p, a, b, y in rows:
            if p in test:
                x1, x2 = int(ranks[(p, a)]), int(ranks[(p, b)])
                prediction = (x1 > x2) - (x1 < x2)
                counts[(y, prediction)] += 1
                total += 1
                correct += prediction == y
        print("Fold", i, correct, total)
    print("Held out by subject, actual rows and predicted columns FIRST, EQUAL, SECOND")
    for y in (-1, 0, 1):
        print([counts[(y, x)] for x in (-1, 0, 1)])
    print("Total correct", sum(counts[(y, y)] for y in (-1, 0, 1)), len(rows))


if __name__ == "__main__":
    holdout(Path(sys.argv[1]))
