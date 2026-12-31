"""Measure exposure to the actual gap, both empty and occupied."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.rephrase.exchanges import OUT, anchors, sentences
from ai.training.rephrase.optional import evidence, slots

if TYPE_CHECKING:
    from ai.training.rephrase.optional import Slot


def positions() -> Counter[Slot]:
    """Read the counts at each witnessed immediate pair of endpoints."""
    counts: Counter[Slot] = Counter()
    with (OUT / "positions.tsv").open(encoding="utf-8") as f:
        for line in f:
            left, part, right, n = line.split("\t")
            counts[(left, tuple(part.split()), right)] = int(n)
    return counts


def main() -> None:
    """Count occurrences only where a confirmed exchange exists."""
    counts: Counter[Slot] = Counter()
    for (left, x, y, right), _ in anchors():
        counts[(left, x, right)] = 0
        counts[(left, y, right)] = 0
    for left, part, right in evidence():
        counts[(left, part, right)] = 0
        counts[(left, (), right)] = 0
    for row in sentences():
        for _, slot in slots(row, empty=True):
            if slot in counts:
                counts[slot] += 1
    with (OUT / "positions.tsv").open("w", encoding="utf-8") as f:
        for (left, part, right), n in counts.items():
            if not n:
                raise ValueError("Missing position")
            print(left, " ".join(part), right, n, sep="\t", file=f)
    print(len(counts), "anchored intervals", counts.total(), "total occurrences")


if __name__ == "__main__":
    main()
