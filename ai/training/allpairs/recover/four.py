"""Verify a pair of four-position ambiguities directly on the prepared text."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.allpairs.trades.verify import relative
from ai.training.completion.index import ROOT

from .run import HERE

if TYPE_CHECKING:
    from ai.training.allpairs.trades.verify import Bag, Row


def verify(a: Bag, b: Bag) -> None:
    """Enumerate every ordered relative query, allowing repeated positions."""
    for left, right in [
        (a, b),
        (tuple(("", *r, " ") for r in a), tuple(("", *r, " ") for r in b)),
    ]:
        if relative(left, 4) != relative(right, 4):
            raise ValueError("Relative four-position counts distinguish the bags")
    if Counter(p for r in a for p in combinations(enumerate(r), 4)) == Counter(
        p for r in b for p in combinations(enumerate(r), 4)
    ):
        raise ValueError("Missing absolute distinction")

    # Distinct slots in increasing order suffice to prove a difference.
    def higher(rows: Bag) -> Counter[tuple[tuple[int, str], ...]]:
        return Counter(
            tuple((i - key[0][0], w) for i, w in key)
            for r in rows
            for key in combinations(enumerate(r), 5)
        )

    if higher(a) == higher(b):
        raise ValueError("Missing distinction at order five")


def main() -> None:
    """Verify the source and the two disjoint switches independently of inversion."""
    data = (HERE / "four.tsv").read_text(encoding="utf-8").splitlines()
    groups: dict[tuple[int, int], list[int]] = defaultdict(list)
    for line in data:
        number, sign, i = map(int, line.split())
        groups[(number, sign)].append(i)
    if set(groups) != {(g, s) for g in (1, 2) for s in (-1, 1)} or any(
        len(indices) != 16 for indices in groups.values()
    ):
        raise ValueError("Incomplete certificate")
    indices = {i for group in groups.values() for i in group}
    source = ROOT / "tatoeba/train.txt"
    with source.open(encoding="utf-8") as rows:
        actual = {
            i: tuple(line.casefold().split())
            for i, line in enumerate(rows)
            if i in indices
        }
    seen = set(actual.values())
    if len(seen) != 64:
        raise ValueError("Expected disjoint choices")
    count: Counter[Row] = Counter()
    lengths = {len(row) for row in seen}
    with source.open(encoding="utf-8") as rows:
        for line in rows:
            if (
                line.count(" ") + 1 in lengths
                and (r := tuple(line.casefold().split())) in seen
            ):
                count[r] += 1
    if count != Counter(seen):
        raise ValueError("Expected one copy of each type")
    for g in [1, 2]:
        verify(*(tuple(actual[i] for i in groups[(g, s)]) for s in [-1, 1]))
        print("group", g, "verified")


if __name__ == "__main__":
    main()
