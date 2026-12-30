"""Compress the partial distance order, checking ties and open questions."""

from __future__ import annotations

import csv
import sys
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass
from graphlib import TopologicalSorter
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import words
from ai.inference.experiments.algorithms.chains import Closure

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row
    from ai.inference.experiments.algorithms.chains import Pair

type Graph = list[set[int]]


def _reverse(g: Graph) -> Graph:
    ret: list[set[int]] = [set() for _ in g]
    for a, targets in enumerate(g):
        for b in targets:
            ret[b].add(a)
    return ret


def _reach(g: Graph) -> Graph:
    """Compute reflexive closure in reverse topological order."""
    full = [{a} for a in range(len(g))]
    for a in TopologicalSorter(dict(enumerate(g))).static_order():
        for b in g[a]:
            full[a].update(full[b])
    return full


def _reduce(g: Graph) -> Graph:
    full = _reach(g)
    back = _reverse(full)
    return [
        {b for b in targets if len(full[a] & back[b]) == 2}
        for a, targets in enumerate(g)
    ]


@dataclass
class Record:
    """Map observed pair indices to the original classes."""

    pairs: list[Pair]
    groups: list[int]
    support: Graph
    graph: Graph

    @classmethod
    def load(cls, rows: list[Row]) -> Record:
        """Canonicalize groups in order of first appearance in the sorted pairs."""
        reference = Closure(rows)
        pairs = sorted({(min(p, t), max(p, t)) for p, a, b, _ in rows for t in (a, b)})
        groups = []
        numbering: dict[int, int] = {}
        for pair in pairs:
            i = reference.class_id(pair)
            if i is None:
                raise ValueError(pair)
            groups.append(numbering.setdefault(i, len(numbering)))
        index = dict(zip(pairs, groups, strict=True))
        support: Graph = [set() for _ in numbering]
        graph: Graph = [set() for _ in numbering]
        for pair, c in index.items():
            support[c].update(pair)
        for p, a, b, v in rows:
            if not v:
                continue
            left = index[(min(p, a), max(p, a))]
            right = index[(min(p, b), max(p, b))]
            if v < 0:
                graph[left].add(right)
            else:
                graph[right].add(left)
        return cls(pairs, groups, support, _reduce(graph))


@dataclass
class Code:
    """Store a row and optionally a local class number per old class."""

    graph: Graph
    row: list[int]
    tag: list[int]
    width: int

    @classmethod
    def plain(cls, graph: Graph) -> Code:
        """Leave each class in its own row."""
        return cls(graph, list(range(len(graph))), [0] * len(graph), 0)

    def expand(self) -> Graph:
        """All reachable classes including self, treating untagged merges as ties."""
        result = _reach(self.graph)
        by_row: Graph = [set() for _ in self.graph]
        for x, r in enumerate(self.row):
            by_row[r].add(x)
        out = [{x} for x in range(len(self.row))]
        for x, r in enumerate(self.row):
            for dest in result[r]:
                if r != dest or not self.width:
                    out[x].update(by_row[dest])
        return out

    def store(self, source: Record, path: Path) -> None:
        """Write 32-bit group lookup and sorted strict reachability rows."""
        order = list(
            reversed(
                tuple(TopologicalSorter(dict(enumerate(self.graph))).static_order())
            )
        )
        rank = {v: i for i, v in enumerate(order)}
        codes = [(rank[self.row[x]] << self.width) | self.tag[x] for x in source.groups]
        offsets = [0]
        ids = []
        full = _reach(self.graph)
        for u in order:
            ids.extend(sorted(rank[v] for v in full[u] - {u}))
            offsets.append(len(ids))
        with path.open("wb") as f:
            array(
                "I",
                [len(codes), len(order), len(ids), self.width, *codes, *offsets, *ids],
            ).tofile(f)


def _bundle(record: Record, cap: int | None) -> Code:
    """Use no tags when merging only disjoint groups. Otherwise cap bundle size."""
    graph = record.graph
    incoming = _reverse(graph)
    bins: dict[tuple[frozenset[int], frozenset[int]], list[int]] = defaultdict(list)
    for x in range(len(graph)):
        bins[(frozenset(incoming[x]), frozenset(graph[x]))].append(x)
    row = [0] * len(graph)
    tags = [0] * len(graph)
    supports: Graph = []
    sizes: list[int] = []
    for group in bins.values():
        available: list[int] = []
        for x in sorted(group, key=lambda i: -len(record.support[i])):
            for r in available:
                fits = (
                    sizes[r] < cap if cap else supports[r].isdisjoint(record.support[x])
                )
                if fits:
                    break
            else:
                r = len(sizes)
                available.append(r)
                sizes.append(0)
                supports.append(set())
            row[x] = r
            supports[r].update(record.support[x])
            if cap:
                tags[x] = sizes[r]
            sizes[r] += 1
    compact: Graph = [set() for _ in sizes]
    for x, targets in enumerate(graph):
        compact[row[x]].update(row[y] for y in targets)
    return Code(compact, row, tags, max(tags).bit_length())


def _shortcut(record: Record) -> Code:
    """Insert a private strict comparison only if at least two covers disappear."""
    g = [set(targets) for targets in record.graph]
    reach = _reach(g)
    back = _reverse(reach)
    support = record.support
    count = Counter(
        (x, y)
        for a, targets in enumerate(g)
        for b in targets
        for x in reach[a]
        for y in back[b]
        if x not in reach[y] and y not in reach[x] and support[x].isdisjoint(support[y])
    )
    for x, y in sorted(
        (pair for pair, n in count.items() if n >= 2), key=lambda p: (-count[p], *p)
    ):
        if x in reach[y] or y in reach[x]:
            continue
        before, after = back[x], reach[y]
        if sum(len(g[a] & after) for a in before) < 2:
            continue
        if any(
            not support[a].isdisjoint(support[b])
            for a in before
            for b in after - reach[a]
        ):
            continue
        for a in before:
            g[a] -= after
            reach[a] |= after
        for b in after:
            back[b] |= before
        g[x].add(y)
    if reach != _reach(g) or g != _reduce(g):
        raise ValueError("incorrect reduction")
    return Code.plain(g)


def _metrics(source: Record, code: Code, *, exact: bool) -> list[int]:
    """Check every old class pair including unreachable pairs."""
    original = _reach(source.graph)
    decoded = code.expand()
    if len(set(zip(code.row, code.tag, strict=True))) != len(original) and exact:
        raise ValueError("distinct classes need tags")
    extra = 0
    for x, targets in enumerate(decoded):
        if original[x] - targets:
            raise ValueError("missing comparisons")
        for y in targets - original[x]:
            if exact or not source.support[x].isdisjoint(source.support[y]):
                raise ValueError("invented comparison")
            extra += 1
    # Keep only forced comparisons between classes with common subjects.
    # Every original edge is one such comparison.
    projection = [
        {
            y
            for y in targets
            if y != x and not source.support[x].isdisjoint(source.support[y])
        }
        for x, targets in enumerate(decoded)
    ]
    if _reach(projection) != original:
        raise ValueError("projected answers failed to recover original paths")
    p = len(source.pairs)
    n = len(code.graph)
    h = sum(map(len, code.graph))
    r = sum(map(len, _reach(code.graph))) - n
    return [n, h, r, code.width, extra, 4 * (p + n + 1 + h), 4 * (p + n + 1 + r)]


def _queries(source: Record, path: Path, reference: Closure) -> None:
    by_subject: dict[int, list[int]] = defaultdict(list)
    for i, (x, y) in enumerate(source.pairs):
        by_subject[x].append(i)
        by_subject[y].append(i)
    full = _reach(source.graph)
    data = array("I")
    for p, pairs in by_subject.items():
        for a, b in combinations(pairs, 2):
            x, y = source.groups[a], source.groups[b]
            mask = 2 if x == y else 1 if y in full[x] else 4 if x in full[y] else 7
            u, v = source.pairs[a]
            i, j = source.pairs[b]
            answers = reference.answer(p, u + v - p, i + j - p)
            if mask != sum(1 << (value + 1) for value in answers):
                raise ValueError("incorrect reference")
            data.extend((a, b, mask))
    with path.open("wb") as f:
        data.tofile(f)


def encode(path: Path, root: Path) -> None:
    """Create lookup files, a size report and the complete observed-pair workload."""
    root.mkdir(exist_ok=True, parents=True)
    rows = words(path)
    source = Record.load(rows)
    _queries(source, root / "questions", Closure(rows))
    square = Record.load([(0, 1, 2, -1), (1, 0, 3, -1), (2, 3, 0, -1), (3, 2, 1, -1)])
    if _metrics(square, _bundle(square, None), exact=False)[:3] != [2, 1, 1]:
        raise ValueError("alternating square")
    _metrics(square, _bundle(square, 2), exact=True)
    with (root / "sizes.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "layout",
                "groups",
                "arrows",
                "successors",
                "bits",
                "extra",
                "graph_bytes",
                "closure_bytes",
            ]
        )
        for name, code in (
            ("base", Code.plain(source.graph)),
            ("strict", _shortcut(source)),
            ("merge", _bundle(source, None)),
            ("two", _bundle(source, 2)),
            ("tag", _bundle(source, 16)),
        ):
            writer.writerow(
                [name, *_metrics(source, code, exact=name in {"base", "two", "tag"})]
            )
            code.store(source, root / name)


if __name__ == "__main__":
    encode(Path(sys.argv[1]), Path(sys.argv[2]))
