"""Find the same intervals independently by exhaustive enumeration in Python."""

from __future__ import annotations

from collections import defaultdict
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import (
    DATA,
    END,
    PAIRS,
    START,
    Window,
    windows,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Flanks = tuple[str, str, str, str]
type Place = tuple[int, int]


class Comparison(NamedTuple):
    """Half-open positions of two occupants."""

    i: int
    j: int
    a: int
    b: int

    def precedes(self, q: Comparison) -> bool:
        """Demand compatible ordering in the two versions."""
        return self.j <= q.i and self.b <= q.a


def columns(words: list[str]) -> dict[Flanks, list[Place]]:
    """Group every possible span by its surrounding words."""
    groups: dict[Flanks, list[Place]] = defaultdict(list)
    for i, w in product(range(2, len(words) - 2), range(1, 4)):
        j = i + w
        if j + 1 < len(words):
            groups[(words[i - 2], words[i - 1], words[j], words[j + 1])].append((i, j))
    return groups


def compatible(old: list[str], new: list[str]) -> list[Comparison]:
    """Discard repeated contexts, matching edges, overlap and crossings."""
    left, right = columns(old), columns(new)
    pairs = []
    for anchors in left.keys() & right.keys():
        if len(left[anchors]) != 1 or len(right[anchors]) != 1:
            continue
        ((i, j),) = left[anchors]
        ((a, b),) = right[anchors]
        if old[i] != new[a] and old[j - 1] != new[b - 1]:
            pairs.append(Comparison(i, j, a, b))
    return sorted(
        p for p in pairs if all(q == p or p.precedes(q) or q.precedes(p) for q in pairs)
    )


def different(file: Path) -> Iterator[Window]:
    """Reproduce raw changes without referring to the first implementation."""
    with file.open(encoding="utf-8") as f:
        for line in f:
            page, rev, one, two, x, y = line.rstrip("\n").split("\t")
            if x == y:
                continue
            old = [START, *x.split(), END]
            new = [START, *y.split(), END]
            for i, j, a, b in compatible(old, new):
                yield Window(
                    int(page),
                    int(rev),
                    int(one),
                    int(two),
                    i - 1,
                    a - 1,
                    int(old[:i] == new[:a]),
                    int(old[j:] == new[b:]),
                    " ".join(old[i:j]),
                    " ".join(new[a:b]),
                    old[i - 2],
                    old[i - 1],
                    old[j],
                    old[j + 1],
                )


def verify(source: Path, folder: Path) -> int:
    """Compare old and new spellings, all offsets, surrounding Masses and flags."""
    n = 0
    for want, got in zip(different(source), windows(folder), strict=True):
        if want != got:
            raise ValueError((want, got))
        n += 1
    return n


if __name__ == "__main__":
    print("windows", verify(PAIRS / "dev.pairs.tsv", DATA / "dev"))
