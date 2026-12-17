"""Follow the symmetry-weighted class splits in either direction."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import groupby
from math import ceil, comb, factorial
from typing import TYPE_CHECKING

from . import probes, symmetry, symmetry_tail
from .codec import validate
from .digits import require
from .joint_degrees import System
from .matrix import permute
from .tied_rows import Leaf

if TYPE_CHECKING:
    from .palette import Graph
    from .symmetry import Block


@lru_cache(maxsize=4096)
def width(test: System, k: int, *, messages: bool) -> Fraction:
    """Compute one representative's raw width before the naming factor."""
    amount = Fraction(symmetry.mass(test))
    if not messages or not amount:
        return amount
    amount -= symmetry_tail.early(test, k)
    if amount > 0:
        amount -= symmetry_tail.tail(test, k)
    return max(Fraction(0), amount)


def terminal(labels: Block, k: int) -> bool:
    """Check for a safe shortcut when no future stop or large tie is possible."""
    groups = Counter(labels)
    return (
        len(groups) >= k and sum(v for v in groups.values() if v > 1) <= symmetry.LIMIT
    )


@dataclass
class Path:
    """Rank by adding earlier widths, or unrank by locating a point."""

    n: int
    k: int
    point: int | None
    messages: bool
    start: Fraction = Fraction(0)
    copies: int = 1

    def split(self, old: System, seen: Block) -> Block:
        """Build the histogram of the next column, in increasing old label order."""
        high = 1 << (old.k - 1)
        observed = Counter(x % (high * 2) for x in seen)
        chosen: list[int] = []
        for color, group in groupby(old.answers):
            size = len(tuple(group))
            end = len(chosen) + size
            later = old.answers[end:]
            for z in range(size + 1):
                table = (
                    *chosen,
                    *([color] * (size - z)),
                    *([color + high] * z),
                    *later,
                )
                test = System(old.rows, table, old.k, (1 << self.n) - (1 << end))
                ways = self.copies * comb(size, z)
                if self.point is None and observed[color + high] == z:
                    break
                amount = width(test, self.k, messages=self.messages) * ways
                if self.point is not None and self.point < self.start + amount:
                    break
                self.start += amount
            else:
                raise ValueError("No child contains the requested point")
            self.copies = ways
            chosen = list(table[:end])
        return tuple(sorted(chosen))

    def follow(self, seen: Block = ()) -> Leaf:
        """Visit only occupied classes, stopping when the orbit code can take over."""
        labels = (0,) * self.n
        rows = {0: 1}
        for j in range(1, self.k + 1):
            inputs = tuple(rows[c] for c in labels)
            labels = self.split(System(inputs, labels, j), seen)
            if terminal(labels, self.k):
                leaf = Leaf(System(probes.inputs(labels, j), labels, j))
                require(
                    self.copies * leaf.divisor == factorial(self.n),
                    "Incorrect terminal multiplicity",
                )
                return leaf
            extra = probes.advance(rows, set(labels), j)
            if extra is None:
                break
            rows = extra
        raise ValueError("No terminal orbit interval")

    def locate(self, graph: Graph, labels: Block) -> tuple[int, Block]:
        """Rank inside the reached leaf and report the composition of orders."""
        leaf = self.follow(labels)
        limit = 1 << leaf.k
        order = tuple(sorted(range(self.n), key=lambda i: labels[i] % limit))
        index, second = leaf.save(permute(graph, order))
        return index, tuple(order[i] for i in second)

    def recover(self) -> Graph:
        """Unrank from the known point in a full symmetry interval."""
        if self.point is None:
            raise ValueError("Unranking requires a point")
        leaf = self.follow()
        return leaf.load((self.point - self.start) // factorial(self.n))


@lru_cache(maxsize=128)
def count(n: int) -> int:
    """Give the guaranteed number of messages, using a single trivial one if needed."""
    if n < symmetry_tail.MIN_VERTICES:
        return 1
    return max(1, ceil(symmetry_tail.root(n, 2 * n // 5) / factorial(n)))


def send(n: int, message: int) -> Graph:
    """Encode a message into a graph that can be arbitrarily relabeled."""
    total = count(n)
    require(0 <= message < total, "Message outside usable orbit intervals")
    if total == 1:
        return (0,) * n
    return Path(n, 2 * n // 5, message * factorial(n), messages=True).recover()


def receive(graph: Graph) -> int:
    """Recover the original index from the received graph."""
    validate(graph)
    n = len(graph)
    if count(n) == 1:
        return 0
    k = 2 * n // 5
    labels, _ = probes.trace(graph, k)
    path = Path(n, k, None, messages=True)
    rank, _ = path.locate(graph, labels)
    message = ceil(path.start / factorial(n)) + rank
    require(message < count(n), "Unused message index")
    return message
