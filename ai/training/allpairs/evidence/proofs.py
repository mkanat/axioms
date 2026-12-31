"""Reopen all narrow links, retaining the positions used to make each inference."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.reciprocity.align import narrow, ordered

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.reciprocity.align import Matrix, Pair, Shared

type Triple = tuple[str, str, str]
type Edge = tuple[Pair, Triple, Triple]
type Graph = defaultdict[Pair, list[Edge]]


class Position(NamedTuple):
    """One observed center position, with document identifier."""

    document: str
    row: int
    center: int


type Proof = tuple[Position, ...]
type Index = defaultdict[Triple, list[Position]]
type Side = defaultdict[str, defaultdict[str, set[str]]]


def windows(line: str) -> Iterator[Triple]:
    """Stay inside the source row."""
    words = line.casefold().split()
    return zip(words, words[1:], words[2:], strict=False)


def index(rows: Iterable[tuple[str, str]], m: Matrix) -> Index:
    """Index every occurrence of a qualifying trigram."""
    result: Index = defaultdict(list)
    for i, (doc, line) in enumerate(rows):
        for j, (lft, x, rgt) in enumerate(windows(line), 1):
            if lft != rgt and len(m.frames[(lft, rgt)]) <= 5:
                result[(lft, x, rgt)].append(Position(doc, i, j))
    return result


def graph(m: Matrix) -> tuple[Shared, Graph]:
    """Keep every legal dependent alignment, even if a node is already known."""
    shared, left, right = narrow(m, guarded=False)
    edges: Graph = defaultdict(list)
    for side in left, right:
        for src in sorted(shared):
            a, b = src
            for c in sorted(side[a].keys() & side[b].keys()):
                for x, y in product(side[a][c], side[b][c]):
                    dest = ordered(x, y)
                    if dest not in shared or not any(
                        set(h).isdisjoint((a, b, c)) for h in shared[dest]
                    ):
                        continue
                    rows = (
                        ((a, x, c), (b, y, c))
                        if side is left
                        else ((c, x, a), (c, y, b))
                    )
                    edges[dest].append((src, *rows))
    return shared, edges


def literals(shared: Shared, key: Pair) -> Iterator[tuple[Triple, Triple]]:
    """Two observed fillings of a single slot."""
    for a, b in shared[key]:
        yield (a, key[0], b), (a, key[1], b)


def seeds(shared: Shared, key: Pair) -> Iterator[tuple[Triple, ...]]:
    """Two disjoint slots with both words in both."""
    for (u, v), (w, z) in combinations(literals(shared, key), 2):
        if u[0] not in {w[0], w[2]} and u[2] not in {w[0], w[2]}:
            yield u, v, w, z


def walks(shared: Shared, edges: Graph) -> list[Counter[Pair]]:
    """Count walks ending in a seed within depth d, including repetitions."""
    start = Counter({key: 1 for key in shared if next(seeds(shared, key), None)})
    layers = [start]
    stable = None
    while stable is None or len(layers) < stable + 2:
        previous = layers[-1]
        current = start.copy()
        for key, incoming in edges.items():
            total = sum(previous[src] for src, _, _ in incoming)
            if total:
                current[key] += total
        if stable is None and len(current) == len(previous):
            stable = len(layers)
        layers.append(current)
    return layers


def extend(rows: tuple[Triple, ...], base: Proof, positions: Index) -> Proof | None:
    """Greedily allocate distinct documents, skipping failed extensions."""
    used = {p.document for p in base}
    result = list(base)
    for row in rows:
        for p in positions[row]:
            if p.document not in used:
                used.add(p.document)
                result.append(p)
                break
        else:
            return None
    return tuple(result)


def bridge(
    shared: Shared,
    key: Pair,
    rows: tuple[Triple, Triple],
    base: Proof,
    positions: Index,
) -> Proof | None:
    """Check every disjoint literal frame, keeping the first valid extension."""
    first, second = rows
    excluded = {first[0], first[2], second[0], second[2]}
    for u, v in literals(shared, key):
        if u[0] in excluded or u[2] in excluded:
            continue
        proof = extend((u, v, first, second), base, positions)
        if proof:
            return proof
    return None


def separate(
    shared: Shared, edges: Graph, positions: Index
) -> tuple[dict[Pair, Proof], Counter[Pair]]:
    """Propagate one concrete proof per node, consuming four new documents per step."""
    known: dict[Pair, Proof] = {}
    for key in shared:
        for rows in seeds(shared, key):
            proof = extend(rows, (), positions)
            if proof:
                known[key] = proof
                break
    count: Counter[Pair] = Counter()
    frontier = set(known)
    while frontier:
        pending: dict[Pair, Proof] = {}
        for key, incoming in edges.items():
            for src, first, second in incoming:
                if src not in frontier:
                    continue
                proof = bridge(shared, key, (first, second), known[src], positions)
                if proof:
                    count[key] += 1
                    if key not in known:
                        pending.setdefault(key, proof)
        frontier = set(pending)
        known.update(pending)
    return known, count


def sides(positions: Index) -> tuple[Side, Side]:
    """Index partial matches without checking changed endpoint relationships."""
    left: Side = defaultdict(lambda: defaultdict[(str, set[str])](set))
    right: Side = defaultdict(lambda: defaultdict[(str, set[str])](set))
    for a, x, b in positions:
        left[x][a].add(b)
        right[x][b].add(a)
    return left, right


def partial(indices: tuple[Side, Side], key: Pair, frame: Pair) -> tuple[int, int]:
    """Count fixed endpoints and row pairs disjoint from the sole shared frame."""
    fixed = rows = 0
    for side in indices:
        x, y = side[key[0]], side[key[1]]
        for origin in x.keys() & y.keys():
            if origin in frame:
                continue
            n = len(x[origin].difference(frame)) * len(y[origin].difference(frame))
            fixed += int(n > 0)
            rows += n
    return fixed, rows
