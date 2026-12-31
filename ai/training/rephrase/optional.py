"""Discover positions where both the empty interval and a full interval occur."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.rephrase.exchanges import (
    END,
    KEEP,
    OUT,
    START,
    WIDTH,
    Words,
    sentences,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

type Slot = tuple[str, Words, str]


def slots(row: Words, *, empty: bool = False) -> Iterator[tuple[int, Slot]]:
    """Keep the two ordered endpoints and a contiguous interval of words."""
    for i in range(len(row) + int(empty)):
        left = row[i - 1] if i else START
        for j in range(i + (not empty), min(i + WIDTH, len(row)) + 1):
            if j > i and not row[j - 1][0].isalpha():
                break
            right = row[j] if j < len(row) else END
            yield i, (left, row[i:j], right)


def optional(rows: set[Words]) -> Counter[Slot]:
    """Count different frames witnessing the deletion of each interval."""
    shared: Counter[Slot] = Counter()
    for row in rows:
        count = sum(w[0].isalpha() for w in row)
        if count <= KEEP:
            continue
        for i, slot in slots(row):
            n = len(slot[1])
            if n <= count - KEEP and row[:i] + row[i + n :] in rows:
                shared[slot] += 1
    return shared


def main() -> None:
    """Save evidence about actual positions and removal in distinct English rows."""
    OUT.mkdir(parents=True, exist_ok=True)
    rows = set(sentences())
    shared = optional(rows)
    print(
        len(rows),
        "texts",
        shared.total(),
        "frames",
        len(shared),
        "positions",
        flush=True,
    )
    counts: Counter[Words] = Counter()
    for (_, interval, _), value in shared.items():
        counts[interval] += value
    print(len(counts), "intervals", counts.most_common(20), flush=True)
    with (OUT / "optional.tsv").open("w", encoding="utf-8") as f:
        for (a, b, c), total in sorted(shared.items()):
            print(a, " ".join(b), c, total, sep="\t", file=f)


def evidence() -> Counter[Slot]:
    """Read full-row comparisons before applying them to unseen material."""
    shared: Counter[Slot] = Counter()
    with (OUT / "optional.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            a, b, c, count = line.split("\t")
            shared[(a, tuple(b.split()), c)] = int(count)
    return shared


if __name__ == "__main__":
    main()
