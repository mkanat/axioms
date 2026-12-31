"""Recursive signed-distance matrices of ordered, placed Collections."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator


@dataclass(frozen=True, slots=True, eq=False)
class Node:
    """Canonical within one pool. Coordinates are relative to the first leaf."""

    parts: str | tuple[Node, Node, int]
    last: int
    center: Fraction


@dataclass(frozen=True, slots=True)
class Placement:
    """A particular application of a structural description to a sentence."""

    node: Node
    row: int
    start: int

    @property
    def center(self) -> Fraction:
        """The Collection's midpoint in sentence coordinates."""
        return self.start + self.node.center

    def children(self) -> tuple[Placement, ...]:
        """Keep a terminal axis fixed while refining the other axis."""
        parts = self.node.parts
        if isinstance(parts, str):
            return (self,)
        left, right, shift = parts
        return (
            Placement(left, self.row, self.start),
            Placement(right, self.row, self.start + shift),
        )

    def leaves(self) -> Iterator[tuple[int, str]]:
        """Recover the ordered witness without expanding any matrix."""
        stack: list[Placement] = [self]
        while stack:
            item = stack.pop()
            if isinstance(item.node.parts, str):
                yield item.start, item.node.parts
            else:
                stack.extend(reversed(item.children()))


class Pool:
    """Store one node per distinct translated structure, irrespective of row."""

    def __init__(self) -> None:
        """Start an empty pool."""
        self.nodes: dict[str | tuple[Node, Node, int], Node] = {}

    def atom(self, row: int, position: int, mass: str) -> Placement:
        """Place an observed Mass."""
        if mass not in self.nodes:
            self.nodes[mass] = Node(mass, 0, Fraction(0))
        return Placement(self.nodes[mass], row, position)

    def join(self, left: Placement, right: Placement) -> Placement:
        """Form an ordered pair in one sentence. Intervening gaps are allowed."""
        shift = right.start - left.start
        if left.row != right.row or shift <= left.node.last:
            raise ValueError("Expected two strictly ordered parts of one sentence")
        key = left.node, right.node, shift
        if key not in self.nodes:
            center = (left.node.center + right.node.center + shift) / 2
            self.nodes[key] = Node(key, shift + right.node.last, center)
        return Placement(self.nodes[key], left.row, left.start)


@dataclass(frozen=True, slots=True)
class Cell:
    """A signed distance and, unless terminal, a matrix of child cells."""

    target: Placement
    origin: Placement

    def __post_init__(self) -> None:
        """Require a common frame."""
        if self.target.row != self.origin.row:
            raise ValueError("Distance across sentences needs an explicit alignment")

    @property
    def distance(self) -> Fraction:
        """Apply the paper's target minus origin convention at every depth."""
        return self.target.center - self.origin.center

    @property
    def shape(self) -> tuple[int, int]:
        """A leaf pair has no submatrix."""
        rows = len(self.target.children())
        columns = len(self.origin.children())
        return (0, 0) if rows == columns == 1 else (rows, columns)

    def __getitem__(self, index: tuple[int, int]) -> Cell:
        """Open just the requested entry of this block."""
        i, j = index
        rows, columns = self.shape
        if not 0 <= i < rows or not 0 <= j < columns:
            raise IndexError(index)
        return Cell(self.target.children()[i], self.origin.children()[j])

    def layers(self) -> Iterator[tuple[Fraction, ...]]:
        """Encode each rectangular frontier by its first column and first row."""
        targets = (self.target,)
        origins = (self.origin,)
        while True:
            left = targets[0].center
            right = origins[0].center
            yield tuple(t.center - right for t in targets) + tuple(
                left - o.center for o in origins[1:]
            )
            new_targets = tuple(c for t in targets for c in t.children())
            new_origins = tuple(c for o in origins for c in o.children())
            if len(targets) == len(new_targets) and len(origins) == len(new_origins):
                return
            targets, origins = new_targets, new_origins
