"""Count distinctions made by opening successive submatrices on Brown train."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import pairwise, starmap
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.allpairs.recursive.matrix import Cell, Pool

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.allpairs.recursive.matrix import Placement

TRAIN = Path("tmp/symbols/brown/train.txt")


class Count(NamedTuple):
    """Window pairs across sentences, and windows with a partner."""

    pairs: int
    covered: int


class Census:
    """Accumulate within-row multiplicities before making cross-row pairs."""

    def __init__(self) -> None:
        """Start with no observed windows."""
        self.groups: dict[object, int] = {}
        self.pairs = 0
        self.covered = 0

    def add(self, row: Counter[object]) -> None:
        """Positive size means a group is still confined to one sentence."""
        for key, n in row.items():
            size = self.groups.get(key, 0)
            if size:
                self.pairs += abs(size) * n
                self.covered += n + max(size, 0)
                self.groups[key] = -abs(size) - n
            else:
                self.groups[key] = n

    def result(self) -> Count:
        """Return both opportunity counts."""
        return Count(self.pairs, self.covered)


def bracketings(pool: Pool, items: tuple[Placement, ...]) -> Iterator[Placement]:
    """Try all binary splits of a short nonempty interval."""
    if len(items) == 1:
        yield items[0]
    for i in range(1, len(items)):
        for left in bracketings(pool, items[:i]):
            for right in bracketings(pool, items[i:]):
                yield pool.join(left, right)


def census(selected: set[str], width: int) -> None:
    """Compare all equal-width anchor windows, keeping each witness fixed."""
    pool = Pool()
    windows = 0
    stats: dict[tuple[str, int], Census] = defaultdict(Census)
    with TRAIN.open(encoding="utf-8") as source:
        for row, line in enumerate(source):
            atoms = tuple(
                pool.atom(row, i, w)
                for i, w in enumerate(line.casefold().split())
                if w in selected
            )
            local: dict[tuple[str, int], Counter[object]] = defaultdict(Counter)
            for start in range(len(atoms) - width + 1):
                windows += 1
                items = atoms[start : start + width]
                halves = items
                while len(halves) > 2:
                    halves = tuple(
                        starmap(pool.join, zip(halves[::2], halves[1::2], strict=True))
                    )
                cell = Cell(*halves)
                masses = tuple(a.node for a in items)
                gaps = tuple(b.start - a.start for a, b in pairwise(items))
                for depth, layer in enumerate(((), *cell.layers())):
                    local[("positions", depth)][layer] += 1
                    local[("with_mass", depth)][(masses, layer)] += 1
                local[("positions", -1)][gaps] += 1
                local[("with_mass", -1)][(masses, gaps)] += 1
            for key, counts in local.items():
                stats[key].add(counts)
    print(width, windows, windows * (2 * width - 2), len(pool.nodes))
    for mode in ("positions", "with_mass"):
        results = [stats[(mode, d)].result() for d in range(width.bit_length())]
        if results[-1] != stats[(mode, -1)].result() or any(
            a.pairs < b.pairs or a.covered < b.covered for a, b in pairwise(results)
        ):
            raise AssertionError("Inconsistent refinement")
        print(mode, results)


def main() -> None:
    """Enumerate small groupings and audit selected anchors in train."""
    pool = Pool()
    for width in range(1, 9):
        atoms = tuple(pool.atom(0, i, "a") for i in range(width))
        roots = list(bracketings(pool, atoms))
        print(width, len(roots), len({r.center for r in roots}))
    counts: Counter[str] = Counter()
    with TRAIN.open(encoding="utf-8") as source:
        for line in source:
            counts.update(line.casefold().split())
    selected = set(sorted(counts, key=lambda w: (-counts[w], w))[:16])
    for width in (4, 8, 16):
        census(selected, width)


if __name__ == "__main__":
    main()
