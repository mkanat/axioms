"""Recover labeled edge intersections and graph stars from yes/no subset tests."""

from __future__ import annotations

from itertools import combinations, permutations
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Iterable

type Edge = tuple[int, int]
type Edges = frozenset[Edge]
type Masks = tuple[int, ...]
type Cloud = frozenset[int]

MIN_STAR = 4
PATH_EDGES = 2


def bits(word: int) -> list[int]:
    """Return the individual powers of two making up a mask."""
    return [1 << i for i in range(word.bit_length()) if word >> i & 1]


def join(labels: Iterable[int]) -> int:
    """Take the union of the specified labels."""
    out = 0
    for label in labels:
        out |= label
    return out


def profile(edges: Edges, tags: Masks, size: int) -> Cloud:
    """List the positive queries without retaining any source vertices."""
    return frozenset(
        sum(row)
        for a, b in edges
        for row in combinations(bits(tags[a] & tags[b]), size)
    )


def recover(profile_bits: Cloud, level: int, split: int) -> tuple[Cloud, Edges]:
    """First recover pair intersections, then stars and their union labels."""
    # Exchange one marker. The new query shares too many positions
    # with the old one to arise from any other edge.
    markers = bits(join(profile_bits))
    rest = set(profile_bits)
    pairs: list[int] = []
    while rest:
        seed = min(rest)
        short = seed ^ (seed & -seed)
        pair = sum(bit for bit in markers if not bit & short and short | bit in rest)
        common = short | pair
        pairs.append(common)
        for sub in combinations(bits(common), level):
            rest.remove(sum(sub))
    # Distinct edges meet exactly when their pair labels overlap enough.
    meet = [
        sum(1 << j for j, q in enumerate(pairs) if (p & q).bit_count() >= split)
        for p in pairs
    ]
    stars: dict[int, int] = {}
    for i, j, k in combinations(range(len(pairs)), 3):
        if not (meet[i] >> j & meet[i] >> k & meet[j] >> k & 1):
            continue
        star = meet[i] & meet[j] & meet[k]
        if star.bit_count() >= MIN_STAR and star not in stars:
            stars[star] = join(pairs[b.bit_length() - 1] for b in bits(star))
    recovered = set()
    for i, pair in enumerate(pairs):
        endpoints = sorted(tag for incident, tag in stars.items() if incident >> i & 1)
        equal(len(endpoints), 2, pair)
        equal(endpoints[0] & endpoints[1], pair, endpoints)
        recovered.add((endpoints[0], endpoints[1]))
    return frozenset(pairs), frozenset(recovered)


def annotated(edges: Edges, tags: Masks) -> Edges:
    """Rename vertices by their full incidence masks."""
    return frozenset((min(tags[a], tags[b]), max(tags[a], tags[b])) for a, b in edges)


def labels(n: int, groups: Iterable[tuple[int, ...]]) -> Masks:
    """Use one guard for each column of the given incidence matrix."""
    tags = [0] * n
    for j, members in enumerate(groups):
        for v in members:
            tags[v] |= 1 << j
    return tuple(tags)


def verify(edges: Edges, tags: Masks, level: int, split: int) -> int:
    """Compare both stages to independent data from the input graph."""
    positive = profile(edges, tags, level)
    rows, known = recover(positive, level, split)
    equal(rows, {tags[i] & tags[j] for i, j in edges})
    equal(known, annotated(edges, tags))
    return len(positive)


def matching_checks() -> tuple[int, int]:
    """Every labeled graph on six vertices with minimum degree at least four."""
    n = 6
    tags = labels(n, combinations(range(n), 3))
    all_edges = frozenset(combinations(range(n), 2))
    count = queries = 0
    for k in range(n // 2 + 1):
        for omit in combinations(sorted(all_edges), k):
            if len({i for edge in omit for i in edge}) == 2 * k:
                queries += verify(all_edges.difference(omit), tags, 3, 1)
                count += 1
    return count, queries


def fourth_checks() -> tuple[int, int]:
    """Permute the columns and include positive intersections of disjoint edges."""
    n = 7
    columns = tuple(combinations(range(n), 4))
    all_edges = frozenset(combinations(range(n), 2))
    cycle = [(i, i + 1) for i in range(n - 1)] + [(0, n - 1)]
    count = queries = 0
    for k in range(len(columns)):
        tags = labels(n, columns[k:] + columns[:k])
        edges = all_edges.difference(cycle[: k % (n + 1)])
        queries += verify(edges, tags, 6, 3)
        count += 1
    return count, queries


def align(left: Edges, right: Edges) -> int:
    """Count all bijections identifying the unlabeled ordinary graphs."""
    source = sorted({x for e in left for x in e})
    target = sorted({x for e in right for x in e})
    total = 0
    for p in permutations(target):
        f = dict(zip(source, p, strict=True))
        mapped = frozenset((min(f[x], f[y]), max(f[x], f[y])) for x, y in left)
        total += mapped == right
    return total


def two_modes(*, rigid: bool) -> int:
    """Compare two independent tag orders on the same ordinary subgraph."""
    n = 7
    omitted = (
        [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5), (5, 6)]
        if rigid
        else [(i, i + 1) for i in range(n - 1)] + [(0, n - 1)]
    )
    ordinary: list[Edges] = []
    for k in range(2):
        vertices = range(n + 2)
        edges = frozenset(combinations(vertices, 2)).difference(
            omitted, {(k + 1, n + k)}
        )
        triples = [
            t
            for t in combinations(vertices, 3)
            if sum(e in edges for e in combinations(t, 2)) >= PATH_EDGES
        ]
        if k:
            triples.reverse()
        tags = labels(n + 2, triples)
        positive = profile(edges, tags, 3)
        _, known = recover(positive, 3, 1)
        equal(known, annotated(edges, tags))
        ordinary.append(
            frozenset(
                (x, y) for x, y in known if x not in tags[n:] and y not in tags[n:]
            )
        )
    return align(*ordinary)


def main() -> None:
    """Check reconstruction and a control in which the alignment is ambiguous."""
    print("Matching deletions, positive labels", matching_checks())
    print("Column rotations, positive labels", fourth_checks())
    good, bad = two_modes(rigid=True), two_modes(rigid=False)
    equal(good, 1)
    equal(bad, 14)
    require(good < bad)
    print("Rigid and symmetric alignments", good, bad)


if __name__ == "__main__":
    main()
