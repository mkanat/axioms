"""Recursive storage when the existing classes furnish no further probe.

Use a short explicit stack for the recursion. A graph with every degree
even can stop after just one step on each successive induced subgraph.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import comb, factorial
from typing import TYPE_CHECKING

from . import probe_sets, probes
from .codec import validate
from .digits import Digit, require, restore, subset
from .matrix import bits, mirror, permute, unpack, upper

if TYPE_CHECKING:
    from .distinct import Labels
    from .palette import Graph

RAW = 9
START = 28
END = 999
STEPS = 36


def length(n: int) -> int:
    """Choose a probe limit shared by both endpoints."""
    return min(max(1, n // 2 - 1), STEPS)


def _stop_count(n: int, j: int) -> int:
    return (comb(1 << (j - 1), j) << j) * int(j ** (n - j)) * size(n - j)


def occupied(n: int) -> int:
    """Count all allocated ranges before padding to a power of two."""
    if n <= RAW:
        return 1 << comb(n, 2)
    k = length(n)
    regular = probe_sets.count(n, k) << comb(n - k, 2)
    return regular + sum(_stop_count(n, j) for j in range(1, k))


@lru_cache(maxsize=START)
def _small(n: int) -> int:
    return occupied(n)


def size(n: int) -> int:
    """Use the exact finite sweep for the inductive bound on child lengths."""
    require(0 <= n <= END, "Outside checked storage range")
    if n < START:
        return _small(n)
    return 1 << (comb(n, 2) - factorial(n).bit_length() + 1)


def _offset(n: int, j: int) -> int:
    return sum(_stop_count(n, i) for i in range(1, j))


def _free(graph: Graph, order: tuple[int, ...], j: int) -> Graph:
    return tuple(row >> j for row in permute(graph, order)[j:])


def _sorted(graph: Graph, labels: Labels, k: int) -> tuple[int, tuple[int, ...]]:
    n = len(graph)
    first = tuple(sorted(range(n), key=lambda i: labels[i]))
    table = tuple(labels[i] for i in first)
    rows = probes.inputs(table, k)
    witness = tuple(first[i] for i in probes.order(rows, k))
    free = bits(_free(graph, witness, k), upper(n - k))
    code = probe_sets.encode(table, k) * free.size + free.value
    return _offset(n, k) + code, witness


def _read_sorted(n: int, k: int, code: int) -> Graph:
    index, free = divmod(code, 1 << comb(n - k, 2))
    labels = probe_sets.decode(n, k, index)
    rows = probes.inputs(labels, k)
    order = probes.order(rows, k)
    return probes.complete(
        tuple(labels[i] for i in order),
        tuple(rows[i] for i in order),
        k,
        free,
    )


@dataclass
class SaveFrame:
    """Save one pivot of each color and postpone the other vertices' order."""

    start: int
    pivots: tuple[int, ...]
    rest: tuple[int, ...]
    names: tuple[int, ...]

    def attach(
        self, child: int, witness: tuple[int, ...]
    ) -> tuple[int, tuple[int, ...]]:
        """Send the class names in the order the child decoder returns."""
        j = len(self.pivots)
        tail = tuple(self.rest[i] for i in witness)
        word = 0
        for v in tail:
            word = word * j + self.names[v]
        return self.start + word * size(len(tail)) + child, self.pivots + tail


def _stop(labels: Labels, j: int) -> SaveFrame:
    n = len(labels)
    flag = 1 << (j - 1)
    prefix = tuple(sorted({c % flag for c in labels}))
    require(len(prefix) == j, "Missing classes at a stop")
    names = tuple(prefix.index(c % flag) for c in labels)
    pivots = tuple(names.index(i) for i in range(j))
    answers = sum((labels[v] // flag) << i for i, v in enumerate(pivots))
    header = (subset(flag, prefix).value << j) | answers
    start = _offset(n, j) + header * int(j ** (n - j)) * size(n - j)
    chosen = set(pivots)
    return SaveFrame(
        start, pivots, tuple(i for i in range(n) if i not in chosen), names
    )


def save(graph: Graph) -> tuple[Digit, tuple[int, ...]]:
    """Recurse only on the graph remaining after an early stop."""
    validate(graph)
    total = size(len(graph))
    stack: list[SaveFrame] = []
    while len(graph) > RAW:
        k = length(len(graph))
        labels, j = probes.trace(graph, k)
        if j == k:
            code, witness = _sorted(graph, labels, k)
            break
        frame = _stop(labels, j)
        stack.append(frame)
        graph = _free(graph, frame.pivots + frame.rest, j)
    else:
        code = bits(graph, upper(len(graph))).value
        witness = tuple(range(len(graph)))
    for frame in reversed(stack):
        code, witness = frame.attach(code, witness)
    return Digit(code, total), witness


@dataclass
class LoadFrame:
    """Store the answers for the j pivots and the vertices that follow them."""

    labels: Labels
    j: int

    def attach(self, child: Graph) -> Graph:
        """Use all edges in the decoded smaller graph as free entries."""
        free = bits(child, upper(len(child)))
        return probes.complete(
            self.labels, probes.inputs(self.labels, self.j), self.j, free.value
        )


def _read_stop(n: int, j: int, code: int) -> tuple[LoadFrame, int]:
    header, child = divmod(code, size(n - j))
    table, word = divmod(header, int(j ** (n - j)))
    flag = 1 << (j - 1)
    prefix = restore(flag, j, table >> j)
    pivots = tuple(c | (((table >> i) & 1) * flag) for i, c in enumerate(prefix))
    lookup = []
    for _ in range(n - j):
        word, i = divmod(word, j)
        lookup.append(pivots[i])
    return LoadFrame((*pivots, *reversed(lookup)), j), child


def load(n: int, code: int) -> Graph:
    """Recover a graph from the value alone, including successive early stops."""
    require(0 <= code < size(n), "Outside graph range")
    stack: list[LoadFrame] = []
    while n > RAW:
        k = length(n)
        for j in range(1, k):
            width = _stop_count(n, j)
            if code < width:
                frame, code = _read_stop(n, j, code)
                stack.append(frame)
                n -= j
                break
            code -= width
        else:
            graph = _read_sorted(n, k, code)
            break
    else:
        graph = tuple(mirror(unpack(code, upper(n))))
    for frame in reversed(stack):
        graph = frame.attach(graph)
    return graph
