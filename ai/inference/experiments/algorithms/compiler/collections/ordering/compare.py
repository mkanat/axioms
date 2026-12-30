"""Compare simple Collection order encodings on complete individual answer sheets."""

from __future__ import annotations

import csv
import itertools
import sys
import zlib
from collections import Counter
from dataclasses import dataclass
from math import comb
from random import Random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Edge = tuple[int, int]
type Answer = tuple[int, int, bool]


@dataclass
class Sheet:
    """The distances incident to each subject, sorted by its given answers."""

    pairs: list[Edge]
    rows: list[list[int]]
    level: list[int]

    @classmethod
    def build(cls, n: int, level: list[int]) -> Sheet:
        """Make adjacent comparisons for every subject, omitting disjoint ones."""
        pairs = list(itertools.combinations(range(n), 2))
        rows: list[list[int]] = [[] for _ in range(n)]
        for k, (i, j) in enumerate(pairs):
            rows[i].append(k)
            rows[j].append(k)
        for row in rows:
            row.sort(key=level.__getitem__)
        return cls(pairs, rows, level)

    def adjacent(self) -> Iterator[Answer]:
        """Yield enough comparisons to imply every individual answer."""
        for row in self.rows:
            for i, j in itertools.pairwise(row):
                yield i, j, self.level[i] == self.level[j]

    def check(self, recovered: list[int]) -> None:
        """Compare consecutive distances to detect changed preferences and ties."""
        for i, j, tie in self.adjacent():
            if recovered[i] > recovered[j] or tie != (recovered[i] == recovered[j]):
                raise ValueError("changed individual answer")


@dataclass
class Graph:
    """Minimum original decisions and the partial order they imply."""

    retained: list[Answer]
    sources: list[int]
    reachable: list[int]
    ranks: list[int]

    @classmethod
    def reduce(cls, sheet: Sheet) -> Graph:
        """Keep a forest inside each tie class and one edge per strict cover."""
        m = len(sheet.pairs)
        parent = list(range(m))

        def find(i: int) -> int:
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        retained: list[Answer] = []
        for i, j, tie in sheet.adjacent():
            if tie and (a := find(i)) != (b := find(j)):
                parent[b] = a
                retained.append((i, j, True))
        sources = [find(i) for i in range(m)]
        groups = sorted(set(sources), key=sheet.level.__getitem__)
        edges: list[dict[int, Answer]] = [{} for _ in range(m)]
        for i, j, tie in sheet.adjacent():
            if not tie:
                edges[sources[i]][sources[j]] = (i, j, False)
        members = [0] * m
        for i, group in enumerate(sources):
            members[group] |= 1 << i
        masks = [0] * m
        heights = [0] * m
        for v in reversed(groups):
            for w in sorted(edges[v], key=sheet.level.__getitem__):
                if masks[v] >> w & 1:
                    continue
                retained.append(edges[v][w])
                masks[v] |= masks[w] | members[w]
                heights[v] = max(heights[v], 1 + heights[w])
        top = max(heights)
        return cls(retained, sources, masks, [top - heights[v] for v in sources])

    def open_disjoint(self) -> int:
        """Count incomparable distance pairs using group sizes."""
        sizes = Counter(self.sources)
        comparable = sum(
            comb(size, 2) + size * self.reachable[v].bit_count()
            for v, size in sizes.items()
        )
        return comb(len(self.sources), 2) - comparable

    def chain(self) -> tuple[list[int], int]:
        """Group by height. Within each level, keep true tie groups together."""
        order = sorted(
            range(len(self.ranks)), key=lambda i: (self.ranks[i], self.sources[i])
        )
        extra = 0
        for i, j in itertools.pairwise(order):
            a, b = self.sources[i], self.sources[j]
            if a != b and not self.reachable[a] >> b & 1:
                extra += 1
        return order, extra


def pack(values: list[int], width: int) -> bytes:
    """Pack unsigned fixed-width integers and check every decoded entry."""
    out = bytearray()
    word = bits = 0
    for v in values:
        word |= v << bits
        bits += width
        while bits >= 8:
            out.append(word & 255)
            word >>= 8
            bits -= 8
    if bits:
        out.append(word)
    pos = word = bits = 0
    for v in values:
        while bits < width:
            word |= out[pos] << bits
            pos += 1
            bits += 8
        if word & ((1 << width) - 1) != v:
            raise ValueError("integer does not round trip")
        word >>= width
        bits -= width
    return bytes(out)


def triples(sheet: Sheet, graph: Graph) -> bytes:
    """Pack subject, first, second and a tie bit. Shorter goes first."""
    k = (len(sheet.rows) - 1).bit_length()
    entries = []
    for i, j, tie in graph.retained:
        p, a = sheet.pairs[i]
        b, c = sheet.pairs[j]
        if p not in {b, c}:
            p, a = a, p
        if b == p:
            b = c
        entries.append((((p << k | a) << k | b) << 1) | tie)
    return pack(entries, 3 * k + 1)


def encode(sheet: Sheet, graph: Graph) -> list[int]:
    """Materialize each candidate and verify the whole individual answer sheet."""
    m = len(sheet.pairs)
    order, extra = graph.chain()
    bits = (m - 1).bit_length()
    ranks = graph.ranks
    levels = max(ranks) + 1
    code = pack(ranks, (levels - 1).bit_length())
    sheet.check(ranks)
    records = []
    stream = [order[0] << 1]
    for i, j in itertools.pairwise(order):
        tie = ranks[i] == ranks[j]
        records.append(((i << bits | j) << 1) | tie)
        stream.append((j << 1) | tie)
    explicit = pack(records, 2 * bits + 1)
    shared = pack(stream, bits + 1)
    recovered = [0] * m
    for previous, token in itertools.pairwise(stream):
        recovered[token >> 1] = recovered[previous >> 1] + (token & 1 == 0)
    sheet.check(recovered)
    decoded = Sheet.build(len(sheet.rows), recovered)
    if list(decoded.adjacent()) != list(sheet.adjacent()):
        raise ValueError("lost original constraints after projection")
    if recovered != ranks:
        raise ValueError("bad order")
    direct = triples(sheet, graph)
    return [
        len(graph.retained),
        m - 1,
        extra,
        graph.open_disjoint(),
        levels,
        len(direct),
        len(explicit),
        len(shared),
        len(code),
        len(zlib.compress(shared, 9)),
        len(zlib.compress(code, 9)),
    ]


def patterns(n: int, seed: int) -> Iterator[tuple[str, list[int]]]:
    """Generate individual sheets from symmetric levels."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Fixed workloads.
    m = comb(n, 2)
    yield "strict", rng.sample(range(m), m)
    yield "bins", [rng.randrange(16) for _ in range(m)]
    labels = rng.sample(range(n), n)
    edges = list(itertools.combinations(labels, 2))
    yield "line", [abs(i - j) for i, j in edges]
    yield "blocks", [(i ^ j).bit_length() for i, j in edges]
    yield "rounds", [i ^ j for i, j in edges]
    # A chain visiting every pair. Permute labels before assigning it.
    slots = {(i, j): k for k, (i, j) in enumerate(itertools.combinations(range(n), 2))}
    levels = [0] * m
    pos = 0
    for i in range(n - 1):
        js = list(range(i + 1, n))
        for j in js if i % 2 else reversed(js):
            a, b = labels[i], labels[j]
            levels[slots[(min(a, b), max(a, b))]] = pos
            pos += 1
    yield "chain", levels


def exhaustive() -> None:
    """Tabulate all complete four-Entity patterns, ignoring disjoint refinements."""
    seen = set()
    counts: Counter[tuple[int, int]] = Counter()
    for levels in itertools.product(range(6), repeat=6):
        if max(levels) + 1 != len(set(levels)):
            continue
        sheet = Sheet.build(4, list(levels))
        key = tuple(sheet.adjacent())
        if key in seen:
            continue
        seen.add(key)
        values = encode(sheet, Graph.reduce(sheet))
        counts[(values[0], values[3])] += 1
    if len(seen) != 3147:
        raise ValueError(len(seen))
    print(sorted(counts.items()), file=sys.stderr)


def main() -> None:
    """Emit one row for each reproducible synthetic input."""
    exhaustive()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "n",
            "seed",
            "input",
            "individual",
            "ordered",
            "extra",
            "open",
            "levels",
            "triples",
            "explicit",
            "stream",
            "ranks",
            "z_stream",
            "z_ranks",
        ]
    )
    for n in (16, 64, 128):
        for seed in range(16):
            for name, levels in patterns(n, seed):
                sheet = Sheet.build(n, levels)
                out.writerow([n, seed, name, *encode(sheet, Graph.reduce(sheet))])


if __name__ == "__main__":
    main()
