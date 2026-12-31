"""Find binary parity classes in short whole training rows."""

from __future__ import annotations

import sys
from collections import defaultdict
from itertools import combinations, product
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = tuple[str, ...]
type Trade = tuple[tuple[Row, ...], tuple[Row, ...]]
LIMITS = {
    "brown": (3, 4),
    "books": (3, 8),
    "wiki": (3, 8),
    "tatoeba": (4, 8),
    "pg19": (4, 7),
}


def frames(rows: set[Row], i: int, j: int) -> Iterator[list[Row]]:
    """Group rows by all positions except two."""
    key = itemgetter(*(k for k in range(len(next(iter(rows)))) if k not in {i, j}))
    groups: dict[object, list[Row]] = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    yield from groups.values()


def eligible(rows: set[Row], i: int, j: int) -> set[Row]:
    """Both coordinates must vary within their shared two-hole frame."""
    return {
        row
        for group in frames(rows, i, j)
        if len(group) > 1
        and any(r[i] != group[0][i] for r in group)
        and any(r[j] != group[0][j] for r in group)
        for row in group
    }


def prune(rows: set[Row], sites: tuple[int, ...]) -> set[Row]:
    """Every two-site flip of an observed corner must itself be observed."""
    while rows:
        size = len(rows)
        for i, j in combinations(sites, 2):
            rows = eligible(rows, i, j)
            if not rows:
                break
        if size == len(rows):
            break
    return rows


def candidates(rows: set[Row], sites: tuple[int, ...]) -> Iterator[Trade]:
    """Propose a binary axis by pairing it with the leftmost variable site."""
    rows = prune(rows, sites)
    if not rows:
        return
    i = sites[0]
    links: dict[tuple[Row, str], dict[int, list[str]]] = defaultdict(
        lambda: defaultdict[(int, list[str])](list)
    )
    for j in sites[1:]:
        for group in frames(rows, i, j):
            for base, other in combinations(sorted(group), 2):
                if base[i] < other[i] and (
                    base[j] < other[j] or (j == sites[-1] and base[j] != other[j])
                ):
                    links[(base, other[i])][j].append(other[j])
    for (base, first), options in links.items():
        for rest in product(*(options[j] for j in sites[1:])):
            sides: tuple[list[Row], list[Row]] = ([], [])
            for bits in product((0, 1), repeat=len(sites)):
                corner = list(base)
                for j, b, value in zip(sites, bits, (first, *rest), strict=True):
                    if b:
                        corner[j] = value
                sides[sum(bits) % 2].append(tuple(corner))
            if rows.issuperset(sides[0]):
                yield tuple(sides[0]), tuple(sides[1])


def search(name: str) -> Iterator[Trade]:
    """Use each pair's eligibility filter across all choices of sites."""
    d, limit = LIMITS[name]
    by_size: dict[int, set[Row]] = defaultdict(set)
    with (Path("tmp/symbols") / name / "train.txt").open(encoding="utf-8") as source:
        for line in source:
            if d <= line.count(" ") + 1 <= limit:
                row = tuple(map(sys.intern, line.casefold().split()))
                if name == "brown":
                    row = (*row[:2], " ".join(row[2:]))
                by_size[len(row)].add(row)
    for n, rows in sorted(by_size.items()):
        possible = {p: eligible(rows, *p) for p in combinations(range(n), 2)}
        for sites in combinations(range(n), d):
            pools = sorted((possible[p] for p in combinations(sites, 2)), key=len)
            yield from candidates(set.intersection(*pools), sites)


def projection(side: tuple[Row, ...]) -> tuple[tuple[int, ...], tuple[Row, ...]]:
    """Retain just the varying columns, with their relative spacing."""
    sites = [i for i, col in enumerate(zip(*side, strict=True)) if len(set(col)) > 1]
    offsets = tuple(i - sites[0] for i in sites)
    return offsets, tuple(sorted(tuple(r[i] for i in sites) for r in side))


def opposite_pairs(trades: list[Trade]) -> int:
    """Count opposite moves on equivalent sites in disjoint frames."""
    return sum(
        1
        for (a, b), (c, d) in combinations(trades, 2)
        if set(a + b).isdisjoint(c + d)
        and projection(a) == projection(d)
        and projection(b) == projection(c)
    )


def main() -> None:
    """Print deterministic, disjoint certificates as zero-based line numbers."""
    for name in sys.argv[1:] or LIMITS:
        trades = sorted(search(name))
        wanted = {" ".join(row) for trade in trades for side in trade for row in side}
        first: dict[str, int] = {}
        with (Path("tmp/symbols") / name / "train.txt").open(
            encoding="utf-8"
        ) as source:
            for index, line in enumerate(source):
                if (
                    line.count(" ") < LIMITS[name][1]
                    and (text := line.strip().casefold()) in wanted
                ):
                    first.setdefault(text, index)
        used: set[Row] = set()

        def priority(trade: Trade, observed: dict[str, int] = first) -> int:
            return -sum(" ".join(r) in observed for r in trade[1])

        for before, after in sorted(trades, key=priority):
            if used.isdisjoint(before + after):
                used.update(before + after)
                site = next(
                    i for i in range(len(before[0])) if before[0][i] != before[-1][i]
                )
                print(
                    name,
                    site,
                    *(first[" ".join(row)] for row in before),
                    sep="\t",
                    flush=True,
                )
        print(name, len(trades), opposite_pairs(trades), file=sys.stderr)


if __name__ == "__main__":
    main()
