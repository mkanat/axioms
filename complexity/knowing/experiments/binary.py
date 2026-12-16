"""Two distinct consequences per row. Return a model or two conflicting paths."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

from .books import FALSE, TRUE, compatible

if TYPE_CHECKING:
    from .books import Formula, Pins

BINARY = 2
type Graph = dict[int, list[int]]


@dataclass(frozen=True)
class Conflict:
    """A literal implies its opposite in both directions."""

    forward: tuple[int, ...]
    back: tuple[int, ...]

    def checks(self, edges: Graph) -> bool:
        """Check the path endpoints and each link against the input graph."""
        a, b = self.forward, self.back
        return (
            bool(a and b)
            and a[0] == b[-1] == -a[-1] == -b[0]
            and all(y in edges.get(x, []) for path in (a, b) for x, y in pairwise(path))
        )


def graph(f: Formula, pins: Pins) -> Graph:
    """Use one edge for a unit and two implications for a binary clause."""
    if len(pins) != f.n or any(p not in {FALSE, TRUE, FALSE | TRUE} for p in pins):
        raise ValueError("Invalid pins")
    out: Graph = {v: [] for i in range(1, f.n + 1) for v in (i, -i)}
    for row in f.clauses:
        c = tuple(dict.fromkeys(row))
        if len(c) > BINARY:
            raise ValueError("Three distinct consequences")
        out[-c[0]].append(c[-1])
        if len(c) == BINARY:
            out[-c[-1]].append(c[0])
    for v, p in enumerate(pins, 1):
        if p in {FALSE, TRUE}:
            a = v if p == TRUE else -v
            out[-a].append(a)
    return out


def _finish(edges: Graph) -> list[int]:
    done: list[int] = []
    seen: set[int] = set()
    for root in edges:
        stack = [(root, False)]
        while stack:
            v, leaving = stack.pop()
            if leaving:
                done.append(v)
            elif v not in seen:
                seen.add(v)
                stack.append((v, True))
                stack.extend((w, False) for w in edges[v] if w not in seen)
    return done


def _path(edges: Graph, start: int) -> tuple[int, ...]:
    queue = deque([start])
    parent = {start: start}
    while queue:
        v = queue.popleft()
        if v == -start:
            path = [v]
            while path[-1] != start:
                path.append(parent[path[-1]])
            return tuple(reversed(path))
        for w in edges[v]:
            if w not in parent:
                queue.append(w)
                parent[w] = v
    raise ValueError("No contradictory path")


def decide(f: Formula, pins: Pins) -> int | Conflict:
    """Compute SCCs in topological order, then check the reported certificate."""
    edges = graph(f, pins)
    reverse: Graph = {v: [] for v in edges}
    for v, targets in edges.items():
        for w in targets:
            reverse[w].append(v)
    component: dict[int, int] = {}
    for index, root in enumerate(reversed(_finish(edges))):
        stack = [root]
        while stack:
            v = stack.pop()
            if v not in component:
                component[v] = index
                stack.extend(reverse[v])
    bits = 0
    for v in range(1, f.n + 1):
        if component[v] == component[-v]:
            proof = Conflict(_path(edges, v), _path(edges, -v))
            if not proof.checks(edges):
                raise ArithmeticError("Conflict failed replay")
            return proof
        if component[v] > component[-v]:
            bits |= 1 << (v - 1)
    if not f.satisfies(bits) or not compatible(bits, pins):
        raise ArithmeticError("Assignment failed replay")
    return bits
