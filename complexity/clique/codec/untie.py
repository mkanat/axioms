"""Send messages by stopping as soon as walks distinguish every vertex."""

from __future__ import annotations

from collections import Counter
from math import comb, factorial
from typing import TYPE_CHECKING, override

from . import probes
from .codec import validate
from .digits import ones, require
from .matrix import Basis, bits, permute, upper
from .palette import colors, full, tag
from .walks import Level, Path, Prefix, _suffix

if TYPE_CHECKING:
    from .palette import Graph
    from .walks import Classes


EXTRA = 3
MINIMUM = 2 * ((1 << EXTRA) - 1)


def length(n: int) -> int:
    """Choose a walk length for the interval check through 999 vertices."""
    return min(n // 2 - EXTRA, 36)


def charge(n: int, k: int, j: int) -> int:
    """Price one unresolved pair before assigning bit j, in units of 2**-n."""
    return (1 << (n - k - EXTRA + j - 1)) + (((1 << k) - (1 << j)) << (j + 1))


def count(n: int, k: int) -> int:
    """Include the entire induced graph available at the last step."""
    require(k >= 1 and k + EXTRA + MINIMUM <= n, "Invalid parameters")
    amount = (1 << n) - comb(n, 2) * charge(n, k, 1)
    unit = factorial(n) << n
    tables = max(0, -(-amount * full(n, k + EXTRA) // unit))
    return tables << comb(n - k - EXTRA, 2)


class Predictions(Prefix):
    """Only a pair with identical old rows can spoil a feasible extension."""

    def __init__(self, n: int, j: int, classes: Classes) -> None:
        """Record the pairs in the unsplit classes."""
        super().__init__(n, j)
        self.remaining = sum(comb(m, 2) for m in classes.values())
        self.groups: list[tuple[int, int]] = []

    @override
    def extend(self, row: int, size: int) -> None:
        """Add a whole class to the fixed set, with no pair straddling it."""
        start = len(self.columns)
        super().extend(row, size)
        if size > 1:
            self.groups.append((start, start + size))
            self.remaining -= comb(size, 2)

    @override
    def bad(self, assigned: int) -> int:
        """Group flip syndromes by old class instead of counting all pairs."""
        syndrome = 0
        for i in ones(assigned):
            syndrome ^= self.columns[i]
        choices = self.remaining + 1 if syndrome == 0 else 0
        for start, end in self.groups:
            seen = Counter[int]()
            for col in self.columns[start:end]:
                choices += seen[col ^ syndrome]
                seen[col] += 1
        return choices << (self.j - len(self.reps))


class Stage(Level):
    """Reserve a fixed amount per remaining tied pair, with no global fee."""

    def __init__(self, n: int, k: int, j: int, classes: Classes) -> None:
        """Charge half the next price per unit of doubled average tie count."""
        super().__init__(n, k, j, classes)
        self.remaining = 1 << n
        self.factor *= full(n, k + EXTRA) // full(n, k)
        self.pair_unit = 1 << (n - EXTRA - 1) if j == k else charge(n, k, j + 1) // 2
        self.checks = Predictions(n, j, classes)


def fresh(classes: Classes, k: int) -> tuple[int, ...]:
    """Keep a basis of singleton rows in reserve before choosing three others."""
    basis = Basis()
    available = tuple(
        c for c in sorted(classes) if classes[c] == 1 and not basis.insert(tag(c, k))
    )
    require(len(available) >= EXTRA, "Insufficient singleton queries")
    return available[:EXTRA]


def _rows(classes: Classes, k: int, chosen: tuple[int, ...]) -> Classes:
    index = {c: 1 << (k + i) for i, c in enumerate(chosen)}
    return {c: tag(c, k) | index.get(c % (1 << k), 0) for c in classes}


class Inspect(Level):
    """Split the remaining classes by adjacency to one distinguished vertex."""

    def __init__(self, path: Path, classes: Classes, chosen: tuple[int, ...]) -> None:
        """Use the known bits of the queried vertex for the new target."""
        k = path.k
        j = k + len(chosen)
        super().__init__(path.n, k + EXTRA, j, classes)
        self.remaining = 1 << path.n
        self.complete = True
        self.rows = _rows(classes, k, chosen)
        self.equations = _suffix(classes, self.rows)
        self.state.rhs = next(c for c in classes if c % (1 << k) == chosen[-1])


def locate(
    path: Path, received: tuple[int, ...] = ()
) -> tuple[int, tuple[int, ...], tuple[int, ...]]:
    """Return the number of probes, sorted answers and corresponding inputs."""
    classes = {0: path.n}
    for j in range(1, path.k + 1):
        stage = Stage(path.n, path.k, j, classes)
        classes = path.refine(classes, stage, received)
        if len(classes) == path.n:
            return j, tuple(classes), tuple(tag(c, j) for c in classes)
    chosen = fresh(classes, path.k)
    for i in range(1, EXTRA + 1):
        extra = Inspect(path, classes, chosen[:i])
        classes = path.refine(classes, extra, received)
        if len(classes) == path.n:
            rows = _rows(classes, path.k, chosen[:i])
            return path.k + i, tuple(classes), tuple(rows[c] for c in classes)
    raise ValueError("No distinguishing length")


def send(n: int, k: int, message: int) -> Graph:
    """Put all unused label positions into edges between nonpivots."""
    require(0 <= message < count(n, k), "Outside transmission range")
    block = 1 << comb(n - k - EXTRA, 2)
    table, tail = divmod(message, block)
    unit = factorial(n) << n
    path = Path(n, k, table * unit)
    j, labels, rows = locate(path)
    first = -(-path.offset // unit)
    order = probes.order(rows, j)
    return probes.complete(
        tuple(labels[i] for i in order),
        tuple(rows[i] for i in order),
        j,
        (table - first) * block + tail,
    )


def observe(graph: Graph, k: int) -> tuple[int, ...]:
    """Append the same three answers from the graph in its received order."""
    labels = colors(graph, k)
    if len(set(labels)) == len(labels):
        return labels
    chosen = fresh(Counter(labels), k)
    out = list(labels)
    for i, c in enumerate(chosen):
        v = labels.index(c)
        for w in ones(graph[v]):
            out[w] |= 1 << (k + i)
    return tuple(out)


def receive(graph: Graph, k: int) -> int:
    """Recover the original prefix and combine the remaining positions."""
    validate(graph)
    n = len(graph)
    labels = observe(graph, k)
    path = Path(n, k, None)
    j, ordered, rows = locate(path, labels)
    positions = {c % (1 << j): i for i, c in enumerate(labels)}
    require(tuple(sorted(positions)) == ordered, "Inconsistent short labels")
    order = probes.order(rows, j)
    arranged = permute(graph, tuple(positions[ordered[i]] for i in order))
    free = bits(tuple(row >> j for row in arranged[j:]), upper(n - j))
    unit = factorial(n) << n
    first = -(-path.offset // unit)
    value = (first << comb(n - k - EXTRA, 2)) + free.value
    require(value < count(n, k), "Unused message slot")
    return value
