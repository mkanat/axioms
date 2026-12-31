"""Exploratory sensitivity to shuffled questions, exposure and one common Mass."""

from __future__ import annotations

from collections import Counter
from functools import cache
from hashlib import sha256
from typing import TYPE_CHECKING

from .discover import Data, half
from .score import agreement, compare, jaccard, read_labels, summarize

if TYPE_CHECKING:
    from .discover import Pair, Scores


def main() -> None:
    """Repeat synonym and antonym trials with alternate hash orders."""
    data = Data()
    data.load()
    labels = read_labels(data)
    kinds = ("synonyms", "antonyms")
    frames = [p for p, k in labels.items() if k in kinds]
    counts = Counter(x for p in frames for x in data.frames[p])
    common = min(counts, key=lambda x: (-counts[x], x))
    print("Most widespread middle in these frames", common, counts[common], len(frames))

    @cache
    def profiles(p: Pair, q: Pair) -> Scores:
        return (
            *agreement(data, p, q),
            jaccard(data.frames[p] - {common}, data.frames[q] - {common}),
        )

    for limit in (False, True):
        groups = [
            [
                p
                for p in frames
                if half(p[0]) == i
                and labels[p] == k
                and (not limit or data.counts[p] == 1)
            ]
            for i in (0, 1)
            for k in kinds
        ]
        rows: list[list[int]] = []
        shares: list[float] = []
        for seed in range(100):
            ordered = [
                sorted(
                    g,
                    key=lambda p, s=seed: sha256(
                        f"{s} {p[0]} {p[1]}".encode()
                    ).digest(),
                )
                for g in groups
            ]
            subset: list[list[int]] = []
            for a, b, c, d in zip(*ordered, strict=False):
                if len(set(a + b + c + d)) == 8:
                    values = zip(
                        profiles(a, c),
                        profiles(b, d),
                        profiles(a, d),
                        profiles(b, c),
                        strict=True,
                    )
                    subset.append([compare(s + t, u + v) for s, t, u, v in values])
            rows.extend(subset)
            shares.append(0.5 + sum(r[0] for r in subset) / (2 * len(subset)))
        print(
            "once" if limit else "all",
            list(map(len, groups)),
            "joint range",
            round(min(shares), 4),
            round(max(shares), 4),
        )
        summarize(rows, ("joint", "marginal", "reverse", "count", "without_common"), 0)


if __name__ == "__main__":
    main()
