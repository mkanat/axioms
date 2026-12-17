"""Storage with exact orbit intervals on tables leaving at most four vertices tied."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import cached_property, lru_cache
from math import comb, factorial
from typing import TYPE_CHECKING

from . import probe_sets, probes, symmetry, two_classes
from .codec import validate
from .digits import Digit, require, restore, subset
from .matrix import bits, mirror, permute, unpack, upper
from .parity_graphs import Parity
from .probe_sets import _sizes
from .storage import Storage
from .symmetry_path import Path
from .symmetry_tail import MIN_VERTICES, SMALL_STOP

if TYPE_CHECKING:
    from .palette import Graph
    from .symmetry import Block


@lru_cache(maxsize=192)
def _ordinary(m: int) -> Storage:
    return Storage(m, max(1, m // 3), min(m, 2 * (m - 1).bit_length()))


def _free(graph: Graph, order: Block, j: int) -> Graph:
    return tuple(x >> j for x in permute(graph, order)[j:])


def _recover(labels: Block, j: int, free: int) -> Graph:
    return probes.complete(labels, probes.inputs(labels, j), j, free)


def _later(graph: Graph, labels: Block, j: int) -> tuple[int, Block]:
    flag = 1 << (j - 1)
    prefix = tuple(sorted({c % flag for c in labels}))
    names = tuple(prefix.index(x % flag) for x in labels)
    first = tuple(names.index(i) for i in range(j))
    rest = tuple(i for i in range(len(graph)) if i not in first)
    child, inner = _ordinary(len(rest)).save(_free(graph, first + rest, j))
    tail = tuple(rest[i] for i in inner)
    last = sum((labels[v] // flag) << i for i, v in enumerate(first))
    head = (subset(flag, prefix).value << j) | last
    for v in tail:
        head = head * j + names[v]
    return head * child.size + child.value, first + tail


def _read_later(n: int, j: int, value: int) -> Graph:
    code = _ordinary(n - j)
    head, index = divmod(value, code.size)
    head, word = divmod(head, int(j ** (n - j)))
    flag = 1 << (j - 1)
    prefix = restore(flag, j, head >> j)
    pivots = tuple(x | ((head >> i & 1) * flag) for i, x in enumerate(prefix))
    rest = []
    for _ in range(n - j):
        word, i = divmod(word, j)
        rest.append(pivots[i])
    graph = code.load(index)
    return _recover((*pivots, *reversed(rest)), j, bits(graph, upper(n - j)).value)


@dataclass(frozen=True)
class Book:
    """Index terminal orbits, large ties and the successive early stopping times."""

    n: int

    @property
    def k(self) -> int:
        """Shared number of allowed adaptive probes."""
        return 2 * self.n // 5

    @property
    def main(self) -> int:
        """Orbit intervals including all padding from discarded paths."""
        return symmetry.root(self.n) // factorial(self.n)

    @cached_property
    def skip(self) -> int:
        """Histogram prefix already covered by orbit intervals."""
        return sum(v for d, v in _sizes(self.n, self.k) if d <= symmetry.LIMIT)

    @cached_property
    def ties(self) -> int:
        """Storage for tables with five or more nonsingleton vertices."""
        return (probe_sets.count(self.n, self.k) - self.skip) << comb(
            self.n - self.k, 2
        )

    @cached_property
    def parity(self) -> tuple[Parity, ...]:
        """Feasible common degree parities."""
        return tuple(Parity(self.n, e) for e in range(2 - self.n % 2))

    @cached_property
    def stops(self) -> tuple[int, ...]:
        """Widths indexed by the first stop, with an unused entry at zero."""
        out = [0, sum(code.size for code in self.parity)]
        if self.k > SMALL_STOP:
            out.append(two_classes.size(self.n))
        for j in range(SMALL_STOP + 1, self.k):
            m = self.n - j
            out.append((comb(1 << (j - 1), j) << j) * int(j**m) * _ordinary(m).size)
        return tuple(out)

    @cached_property
    def size(self) -> int:
        """Total range, with direct storage below seven vertices."""
        if self.n < MIN_VERTICES:
            return 1 << comb(self.n, 2)
        return self.main + self.ties + sum(self.stops)

    def _stop(self, graph: Graph, labels: Block, j: int) -> tuple[int, Block]:
        if j == 1:
            code, order = self.parity[labels[0]].save(graph)
            return code.value + sum(c.size for c in self.parity[: labels[0]]), order
        if j == SMALL_STOP:
            code, order = two_classes.save(graph)
            return code.value, order
        return _later(graph, labels, j)

    def _full(self, graph: Graph, labels: Block) -> tuple[int, Block]:
        if sum(x for x in Counter(labels).values() if x > 1) <= symmetry.LIMIT:
            path = Path(self.n, self.k, None, messages=False)
            rank, order = path.locate(graph, labels)
            return path.start // factorial(self.n) + rank, order
        sorted_ids = tuple(sorted(range(self.n), key=labels.__getitem__))
        table = tuple(labels[i] for i in sorted_ids)
        order = tuple(
            sorted_ids[i] for i in probes.order(probes.inputs(table, self.k), self.k)
        )
        free = bits(_free(graph, order, self.k), upper(self.n - self.k))
        header = probe_sets.encode(table, self.k) - self.skip
        return self.main + header * free.size + free.value, order

    def save(self, graph: Graph) -> tuple[Digit, Block]:
        """Send only the rank and retain an ordering witness for tests."""
        validate(graph)
        require(self.n == len(graph), "Wrong graph size")
        if self.n < MIN_VERTICES:
            return bits(graph, upper(self.n)), tuple(range(self.n))
        labels, j = probes.trace(graph, self.k)
        if j < self.k:
            index, order = self._stop(graph, labels, j)
            require(0 <= index < self.stops[j], "Stop outside allocation")
            index += self.main + self.ties + sum(self.stops[:j])
        else:
            index, order = self._full(graph, labels)
            require(0 <= index < self.main + self.ties, "Table outside allocation")
        return Digit(index, self.size), order

    def _read_full(self, value: int) -> Graph:
        if value < self.main:
            point = (value + 1) * factorial(self.n) - 1
            return Path(self.n, self.k, point, messages=False).recover()
        header, free = divmod(value - self.main, 1 << comb(self.n - self.k, 2))
        table = probe_sets.decode(self.n, self.k, header + self.skip)
        order = probes.order(probes.inputs(table, self.k), self.k)
        return _recover(tuple(table[i] for i in order), self.k, free)

    def load(self, value: int) -> Graph:
        """Decode from the integer and n alone."""
        require(0 <= value < self.size, "Outside the graph code")
        if self.n < MIN_VERTICES:
            return tuple(mirror(unpack(value, upper(self.n))))
        if value < self.main + self.ties:
            return self._read_full(value)
        value -= self.main + self.ties
        for j, width in enumerate(self.stops):
            if value >= width:
                value -= width
                continue
            if j == 1:
                for code in self.parity:
                    if value < code.size:
                        return code.load(value)
                    value -= code.size
                raise ValueError("No parity interval")
            if j == SMALL_STOP:
                return two_classes.load(self.n, value)
            return _read_later(self.n, j, value)
        raise ValueError("Outside allocated ranges")
