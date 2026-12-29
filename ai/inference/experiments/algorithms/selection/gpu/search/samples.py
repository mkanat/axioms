"""Seeded questions between pairs of words that both occur in the input."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row


def universe(rows: list[Row]) -> np.ndarray:
    """List distinct questions with a common subject and two observed pairs."""
    out: dict[int, set[int]] = defaultdict(set)
    for p, a, b, _ in rows:
        out[p].update((a, b))
        out[a].add(p)
        out[b].add(p)
    return np.asarray(  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        [(p, a, b) for p in sorted(out) for a, b in combinations(sorted(out[p]), 2)],
        dtype=np.int32,
    )


def sample(seed: int, pool: np.ndarray, count: int) -> np.ndarray:
    """Ask unique questions in random order with randomized orientation."""
    rand = np.random.default_rng(seed)
    rows = pool[rand.choice(len(pool), size=count, replace=False)]
    flip = rand.integers(2, size=count, dtype=np.int32) == 1  # pyrefly: ignore[partially-unknown-type]
    rows[flip, 1:3] = rows[flip, 2:0:-1]
    return rows
