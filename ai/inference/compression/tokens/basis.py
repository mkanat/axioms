"""A smallest set of premises that forces a given sheet of token judgments.

A vertex denotes an unordered pair of tokens. Only pairs meeting at a token
can be compared directly. All other relationships require a path of premises.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from graphlib import TopologicalSorter
from itertools import combinations, pairwise
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence


class Fact(NamedTuple):
    """The first difference is smaller than the second, or tied if equal."""

    first: int
    second: int
    equal: bool = False


def incident(n: int) -> list[list[int]]:
    """List difference IDs at each token, using lexicographic pair order."""
    if n < 3:
        raise ValueError("A question needs three tokens")
    groups: list[list[int]] = [[] for _ in range(n)]
    for i, (a, b) in enumerate(combinations(range(n), 2)):
        groups[a].append(i)
        groups[b].append(i)
    return groups


def neighbors(n: int, distances: Sequence[int]) -> list[Fact]:
    """Supply only comparisons of consecutive neighbors at each token."""
    if len(distances) != n * (n - 1) // 2:
        raise ValueError("Expected a value for each unordered pair")
    facts = []
    for edges in incident(n):
        ordered = sorted(edges, key=distances.__getitem__)
        facts.extend(
            Fact(i, j, distances[i] == distances[j]) for i, j in pairwise(ordered)
        )
    return facts


def _components(m: int, facts: list[Fact]) -> tuple[list[int], list[Fact]]:
    """Keep a spanning forest of ties. No numerical distances are available."""
    root = list(range(m))

    def find(i: int) -> int:
        while i != root[i]:
            root[i] = root[root[i]]
            i = root[i]
        return i

    forest = []
    for fact in facts:
        if fact.equal:
            a, b = find(fact.first), find(fact.second)
            if a != b:
                root[b] = a
                forest.append(fact)
    return [find(i) for i in range(m)], forest


@dataclass(frozen=True)
class Basis:
    """A reduced set of actual questions and the closure of those premises."""

    n: int
    facts: tuple[Fact, ...]
    _root: tuple[int, ...]
    _reach: tuple[int, ...]

    def compare(self, i: int, j: int) -> int | None:
        """Return -1, 0 or 1 for a forced comparison, None if still open."""
        a, b = self._root[i], self._root[j]
        if a == b:
            return 0
        if self._reach[a] & (1 << b):
            return -1
        if self._reach[b] & (1 << a):
            return 1
        return None

    def proof(self, i: int, j: int) -> list[Fact]:
        """Return a shortest chain of retained judgments, near to far."""
        answer = self.compare(i, j)
        if answer is None:
            raise ValueError("The comparison is undetermined")
        if answer > 0:
            i, j = j, i
        edges: list[list[Fact]] = [[] for _ in self._root]
        for fact in self.facts:
            edges[fact.first].append(fact)
            if fact.equal:
                edges[fact.second].append(Fact(fact.second, fact.first, equal=True))
        parent: dict[int, Fact] = {}
        queue = deque([i])
        while queue:
            a = queue.popleft()
            if a == j:
                break
            for f in edges[a]:
                if f.second != i and f.second not in parent:
                    parent[f.second] = f
                    queue.append(f.second)
        steps = []
        while i != j:
            f = parent[j]
            steps.append(f)
            j = f.first
        return steps[::-1]

    def ranks(self) -> list[int]:
        """Assign one possible ordering to the classes, preserving every premise."""
        return [-self._reach[r].bit_count() for r in self._root]


def reduce_facts(n: int, supplied: Iterable[Fact]) -> Basis:
    """Retain a minimum subset with the same consequences as these judgments."""
    if n < 3:
        raise ValueError("A question needs three tokens")
    pairs = [set(p) for p in combinations(range(n), 2)]
    facts = list(supplied)
    m = len(pairs)
    for i, j, _ in facts:
        if not (0 <= i < m and 0 <= j < m) or len(pairs[i] & pairs[j]) != 1:
            raise ValueError("A premise must compare two different incident pairs")

    root, keep = _components(m, facts)
    outgoing: list[dict[int, Fact]] = [{} for _ in pairs]
    order = TopologicalSorter[int]()
    for f in facts:
        if not f.equal:
            a, b = root[f.first], root[f.second]
            outgoing[a][b] = f
            order.add(b, a)
    # A cycle here would contain a strict comparison and is inconsistent.
    sequence = tuple(order.static_order())
    position = {v: i for i, v in enumerate(sequence)}
    reach = [0] * m
    for a in reversed(sequence):
        # Process nearer successors first. If b is already reachable, an
        # earlier successor supplies a path and this judgment can be omitted.
        for b in sorted(outgoing[a], key=position.__getitem__):
            if not reach[a] & (1 << b):
                keep.append(outgoing[a][b])
                reach[a] |= (1 << b) | reach[b]
    return Basis(n, tuple(keep), tuple(root), tuple(reach))
