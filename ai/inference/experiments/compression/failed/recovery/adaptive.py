"""Test adaptive identification of a coefficient without storing question IDs."""

from __future__ import annotations

import argparse
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.behavior.failed.judgments.words import FRESH
from ai.inference.experiments.compression.failed.recovery.observe import checkpoint
from ai.inference.experiments.compression.failed.recovery.proof import LEVELS
from ai.inference.experiments.compression.failed.recovery.restore import (
    ANCHORS,
    TOKENS,
    units,
)
from numpy import arange, bincount, concatenate, cumsum, int64
from numpy import sum as array_sum

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.inference.experiments.compression.failed.recovery.proof import Ints


def _split(prefix: Ints, low: int, high: int) -> int:
    """Split the interval of possible values as evenly as possible by mass."""
    total = int(prefix[low]) + int(prefix[high])
    t = int(np.searchsorted(prefix, (total + 1) // 2))
    if t > low + 1 and 2 * int(prefix[t]) - total > total - 2 * int(prefix[t - 1]):
        t -= 1
    return min(high - 1, max(low + 1, t))


def question(offset: Ints, column: Ints, cut: int) -> tuple[int, int]:
    """Find actual tokens whose strict ordering reverses across this exact cut."""
    # D_i(x) = offset_i - 2 x column_i + x^2. The common x^2 cancels.
    a, b = LEVELS[cut - 1], LEVELS[cut]
    if (
        int(offset.max()) + 2 * max(abs(a), abs(b)) * int(np.abs(column).max())
        >= 1 << 63
    ):
        raise OverflowError("Candidate scores exceed int64")
    left = offset - 2 * column * a
    right = offset - 2 * column * b
    order = np.argsort(left, kind="stable")
    i, j = order[:-1], order[1:]
    swaps = np.flatnonzero((left[i] < left[j]) & (right[i] > right[j]))
    if not len(swaps):
        raise ValueError("Found no strict token question for the requested split")
    k = int(swaps[0])
    return int(i[k]), int(j[k])


def identify(
    offset: Ints, column: Ints, prefix: Ints, ask: Callable[[int, int], bool]
) -> int:
    """Receive only answers about real tokens, without inspecting the missing value."""
    low, high = 0, len(LEVELS)
    while high - low > 1:
        cut = _split(prefix, low, high)
        i, j = question(offset, column, cut)
        if ask(i, j):
            high = cut
        else:
            low = cut
    if LEVELS[low] == 0:
        raise ValueError("No comparison identifies the sign of zero")
    return LEVELS[low]


def _check(
    offset: Ints, column: Ints, prefix: Ints, target_scores: Ints
) -> tuple[int, int]:
    answers = []

    def oracle(i: int, j: int) -> bool:
        if target_scores[i] == target_scores[j]:
            raise AssertionError("Expected a strict comparison")
        winner = bool(target_scores[i] < target_scores[j])
        answers.append(winner)
        return winner

    result = identify(offset, column, prefix, oracle)
    stream = iter(answers)
    replay = identify(offset, column, prefix, lambda _i, _j: next(stream))
    if replay != result or next(stream, None) is not None:
        raise AssertionError("The comparison transcript did not replay")
    return result, len(answers)


def experiment(table: Ints, anchors: tuple[int, ...], weight: int) -> list[int]:
    """Withhold coordinate zero at each anchor. Keep all reference rows."""
    known = table[[i for i in range(TOKENS) if i not in anchors]]
    column = known[:, 0].copy()
    prefix = arange(len(LEVELS) + 1, dtype=int64)
    if weight:
        count = bincount(np.searchsorted(LEVELS, column), minlength=len(LEVELS))
        prefix += weight * concatenate(([0], cumsum(count)))
    lengths = []
    for token in anchors:
        actual = table[token]
        # The bounds on the pinned checkpoint ensure squared sums fit int64.
        target_scores = array_sum((known - actual) ** 2, axis=1)
        offset = array_sum((known[:, 1:] - actual[1:]) ** 2, axis=1) + column**2
        result, length = _check(offset, column, prefix, target_scores)
        if result != actual[0]:
            raise AssertionError("Comparison answers failed to identify the weight")
        lengths.append(length)
    return lengths


def main() -> None:
    """Repeat the experiment on a disjoint group with the same rules."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    table = units(checkpoint(args.checkpoint)[:TOKENS])
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(args.checkpoint / "tokenizer.json")
    )
    fresh = []
    for word in FRESH:
        (index,) = tokenizer.encode(" " + word).ids
        fresh.append(index)
    for group, anchors in [("original", ANCHORS), ("fresh", tuple(fresh))]:
        for weight in [0, 16]:
            sizes = experiment(table, anchors, weight)
            print(group, weight, sizes, sum(sizes), "binary answers", flush=True)


if __name__ == "__main__":
    main()
