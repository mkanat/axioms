"""Check complete subsets of word data and replace selected rows by cluster trees."""

from __future__ import annotations

import csv
import struct
import sys
from collections import defaultdict
from functools import cache
from itertools import combinations, pairwise, permutations, product, starmap
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import cases, chains

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.experiments.algorithms.cases import Row

type Triple = tuple[int, int, int]
type Block = tuple[int, ...]
type Signs = dict[Triple, Triple]


def _complete(rows: list[Row], graph: chains.Closure) -> Signs:
    neighbors: dict[int, set[int]] = defaultdict(set)
    for p, a, b, _ in rows:
        for x in (a, b):
            neighbors[min(p, x)].add(max(p, x))
    result: Signs = {}
    for i in sorted(neighbors):
        for j in neighbors[i]:
            for k in neighbors[i] & neighbors[j]:
                a, b, c = (
                    graph.answer(i, j, k),
                    graph.answer(j, i, k),
                    graph.answer(k, i, j),
                )
                if len(a) == len(b) == len(c) == 1:
                    result[(i, j, k)] = (next(iter(a)), next(iter(b)), next(iter(c)))
    return result


def _bits(mask: int) -> Iterator[int]:
    while mask:
        yield (mask & -mask).bit_length() - 1
        mask &= mask - 1


def _blocks(triples: set[Triple]) -> tuple[Block, Block]:
    """Count complete subsets by size, keeping one largest example."""
    peers: dict[int, set[int]] = defaultdict(set)
    for triple in triples:
        for x in triple:
            peers[x].update(triple)
    order = sorted(peers, key=lambda x: (len(peers[x]), x))
    ids = {x: i for i, x in enumerate(order)}
    pairs = [0] * len(order)
    after: dict[tuple[int, int], int] = defaultdict(int)
    for triple in triples:
        i, j, k = sorted(ids[x] for x in triple)
        pairs[i] |= (1 << j) | (1 << k)
        pairs[j] |= 1 << k
        after[(i, j)] |= 1 << k

    @cache
    def count(mask: int, rows: Block) -> tuple[Block, Block]:
        if not mask:
            return (1,), ()
        v = (mask & -mask).bit_length() - 1
        without, a = count(mask & (mask - 1), rows[1:])
        keep = rows[0]
        allowed = tuple(
            r & keep & after[(v, i)]
            for i, r in zip(_bits(mask), rows, strict=True)
            if (1 << i) & keep
        )
        with_v, b = count(keep, allowed)
        total = list(without)
        if len(with_v) == len(total):
            total.append(0)
        for k, n in enumerate(with_v):
            total[k + 1] += n
        return tuple(total), max((a, (order[v], *b)), key=len)

    result = count((1 << len(order)) - 1, tuple(pairs))
    count.cache_clear()
    return result


def _ultra(answers: Triple) -> bool:
    return answers in {(0, 0, 0), (0, 1, 1), (1, 0, -1), (-1, -1, 0)}


def _line_quads(ordinary: Signs) -> None:
    """Check all four-point orderings against the small gap witnesses."""
    possible = set(ordinary)
    candidates = {
        (*t, k)
        for t in possible
        for k in {v for u in possible for v in u}
        if k > t[2] and all((a, b, k) in possible for a, b in combinations(t, 2))
    }
    patterns = {
        tuple(starmap(_signs, combinations(order, 3)))
        for x, y, z in product(range(1, 6), repeat=3)
        for order in permutations((0, x, x + y, x + y + z))
    }
    if len(patterns) != 252:
        raise ValueError(len(patterns))
    print("candidates without any tied longest sides", len(candidates))
    print(
        "candidates with any midpoint triple",
        sum(any(0 in ordinary[t] for t in combinations(q, 3)) for q in candidates),
    )
    lines = {
        q
        for q in candidates
        if tuple(ordinary[t] for t in combinations(q, 3)) in patterns
    }
    members = {v for q in lines for v in q}
    fives = [
        (*q, k)
        for q in lines
        for k in members
        if k > q[-1] and all((*t, k) in lines for t in combinations(q, 3))
    ]
    print("line-realizable", len(lines), "potential five", fives)


def _signs(a: int, b: int, c: int) -> Triple:
    ab, ac, bc = abs(a - b), abs(a - c), abs(b - c)
    return ((ab > ac) - (ab < ac), (ab > bc) - (ab < bc), (ac > bc) - (ac < bc))


# Tree code. Internal tokens count their children. Leaf tokens are negative IDs.
def _encode(block: Block, graph: chains.Closure) -> list[int]:
    if len(block) == 1:
        return [-block[0] - 1]
    p = block[0]
    far = next(
        x for x in block[1:] if all(graph.reachable((p, y), (p, x)) for y in block[1:])
    )
    groups: dict[int, list[int]] = {}
    # Find all top-level children, using p or far as an outside reference.
    for a in block:
        for b, child in groups.items():
            if graph.answer(b, a, far if b == p else p) == {-1}:
                child.append(a)
                break
        else:
            groups[a] = [a]
    return [
        len(groups),
        *(v for group in groups.values() for v in _encode(tuple(group), graph)),
    ]


def _decode(data: bytes) -> list[Row]:
    stream = iter(struct.unpack(f"<{len(data) // 4}i", data))

    def walk() -> dict[int, dict[int, int]]:
        token = next(stream)
        if token < 0:
            return {-token - 1: {}}
        children = [walk() for _ in range(token)]
        height = sum(map(len, children))
        neighbors = {v: row for c in children for v, row in c.items()}
        for child in children:
            for row in child.values():
                row.update(dict.fromkeys(neighbors.keys() - child.keys(), height))
        return neighbors

    distances = walk()
    return [
        (x, a, b, -int(row[a] < row[b]))
        for x, row in distances.items()
        for a, b in pairwise(sorted(row, key=row.__getitem__))
    ]


def _outside(
    rows: list[Row],
    selected: dict[int, int],
    graph: chains.Closure,
    local: chains.Closure,
) -> None:
    neighbors: dict[int, set[int]] = defaultdict(set)
    for p, a, b, _ in rows:
        for x in (a, b):
            neighbors[p].add(x)
            neighbors[x].add(p)
    lost = inside = 0
    for p, ns in neighbors.items():
        for a, b in combinations(ns, 2):
            if p in selected and selected[p] == selected.get(a) == selected.get(b):
                inside += 1
            elif local.answer(p, a, b) != graph.answer(p, a, b):
                lost += 1
    print("outside lost", lost, "inside forced", inside)


def _check(rows: list[Row], trees: list[Block], graph: chains.Closure) -> None:
    selected = {v: k for k, t in enumerate(trees) for v in t}
    residual = [
        r
        for r in rows
        if not (
            r[0] in selected
            and selected[r[0]] == selected.get(r[1]) == selected.get(r[2])
        )
    ]
    local = chains.Closure(residual)
    _outside(rows, selected, graph, local)
    bottom = 0
    packed = bytearray()
    recovered = []
    for block in trees:
        codes = _encode(block, graph)
        bottom += sum(
            1
            for i, c in enumerate(codes)
            if c > 0 and all(x < 0 for x in codes[i + 1 : i + c + 1])
        )
        data = struct.pack(f"<{len(codes)}i", *codes)
        packed.extend(data)
        recovered.extend(_decode(data))
    if any(graph.answer(a, b, c) != {v} for a, b, c, v in recovered):
        raise ValueError("added decision")
    restored = chains.Closure([*residual, *recovered])
    if any(restored.answer(a, b, c) != {v} for a, b, c, v in rows):
        raise ValueError("lost decision")
    print(
        "trees",
        len(trees),
        "leaves",
        len(selected),
        "bottom",
        bottom,
        "bytes",
        len(packed),
        "rows removed",
        len(rows) - len(residual),
        "recover",
        len(recovered),
    )
    print("boundary", sum(any(x in selected for x in r[:3]) for r in residual))


def run(path: Path) -> None:
    """Run all counts and the reversible substitution experiment."""
    rows = cases.words(path)
    graph = chains.Closure(rows)
    forced = _complete(rows, graph)
    ultra = {t for t, v in forced.items() if _ultra(v)}
    other = {t: v for t, v in forced.items() if t not in ultra}
    print("midpoints", sum(0 in v for v in other.values()))
    _line_quads(other)
    all_sizes, _ = _blocks(set(forced))
    usizes, largest = _blocks(ultra)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["size", "complete", "ultrametric"])
    for i in range(3, len(all_sizes)):
        out.writerow([i, all_sizes[i], usizes[i] if i < len(usizes) else 0])
    greedy = []
    while ultra:
        _, block = _blocks(ultra)
        greedy.append(block)
        include = set(block)
        ultra = {t for t in ultra if include.isdisjoint(t)}
    _check(rows, [largest], graph)
    _check(rows, greedy, graph)
    _check(rows, [t for t in greedy if len(t) >= 4], graph)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
