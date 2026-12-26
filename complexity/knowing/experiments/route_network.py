"""Physical cells for a binary tree of prefixes and its paths between consecutive depths."""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import product
from typing import TYPE_CHECKING

from .check import require

if TYPE_CHECKING:
    from .reserve_positions import Rows
    from .route_codes import Code, Vector

END, IN = -1, -2
ROOT_NODE = -1
type Role = tuple[int, int, int]
type Arc = tuple[int | None, tuple[int, ...]]


def child(x: int, b: int) -> int:
    """Use the leading one for depth and the low bits for the prefix."""
    depth = x.bit_length() - 1
    return (2 + b) * (1 << depth) + (x ^ (1 << depth))


def parent(x: int) -> int:
    """Delete the last bit of a nonempty prefix."""
    marker = 1 << (x.bit_length() - 2)
    return marker | (x & (marker - 1))


@dataclass(frozen=True, slots=True)
class Cell:
    """A position has two copies in the formula, with separate variables."""

    role: Role
    s: int
    k: int
    tag: Vector

    def endpoints(self, x: int, p: int) -> tuple[int, ...]:
        """List all requests needed to evaluate this position's owner and pointers."""
        t, branch, _ = self.role
        if branch == END:
            return (x, child(x, 0), child(x, 1)) if t < p else (x,)
        return (parent(x), x) if branch == IN else (x, child(x, branch))


def heads(ids: tuple[int, ...]) -> tuple[int, ...]:
    """Allow either physical copy at each candidate child."""
    return tuple(2 * y + z for y in ids for z in (0, 1))


class Network:
    """The constructor enumerates physical locations and local arcs only."""

    def __init__(self, code: Code, basis: Vector) -> None:
        """Build all roles in topological order. Missing roles have dummy addresses."""
        self.code = code
        self.basis = basis
        self.p = len(basis)
        self.cells: list[Cell] = []
        self.ids: dict[Cell, int] = {}
        self.layer: dict[Role, list[int]] = {}
        self.dummy: set[int] = set()
        self.roles: dict[int, list[Role]] = {t: [] for t in range(self.p + 1)}
        for t in range(self.p + 1):
            for part in reversed(range(code.r + 1)):
                self.add_role((t, IN, part), dummy=t == 0)
            self.add_role((t, END, 0), dummy=False)
            for b in (0, 1):
                for part in range(code.r + 1):
                    self.add_role((t, b, part), dummy=t == self.p)
        self.sites = tuple(y for y in range(len(self.cells)) if y not in self.dummy)
        self.arcs = {y: self.next_cells(self.cells[y]) for y in self.sites}
        first = tuple(y for y in self.layer[(0, END, 0)] if not any(self.cells[y].tag))
        self.arcs[ROOT_NODE] = ((None, heads(first)),)

    def add_role(self, role: Role, *, dummy: bool) -> None:
        """Give each address its own index, independently of which tags arise."""
        t, _, _ = role
        self.roles[t].append(role)
        cells: list[int] = []
        for s, k in product(self.code.seeds, repeat=2):
            for z in product(self.code.seeds, repeat=self.code.r):
                v = Cell(role, s, k, z)
                y = len(self.cells)
                if dummy:
                    self.dummy.add(y)
                self.cells.append(v)
                self.ids[v] = y
                cells.append(y)
        self.layer[role] = cells

    def flip(self, c: Cell, i: int, role: Role) -> tuple[int, ...]:
        """Allow just one coordinate to change."""
        return tuple(
            self.ids[replace(c, role=role, tag=(*c.tag[:i], a, *c.tag[i + 1 :]))]
            for a in self.code.seeds
        )

    def next_cells(self, c: Cell) -> tuple[Arc, ...]:
        """Append a bit only when crossing from the outgoing half to the incoming half."""
        t, b, i = c.role
        seeds = self.code.seeds
        if b == END:
            if t == self.p:
                return ()
            return tuple(
                (
                    None,
                    heads(
                        tuple(self.ids[Cell((t, v, 0), c.s, k, c.tag)] for k in seeds)
                    ),
                )
                for v in (0, 1)
            )
        if b == IN:
            if i:
                return ((None, heads(self.flip(c, i - 1, (t, IN, i - 1)))),)
            ids = tuple(self.ids[Cell((t, END, 0), c.s, k, c.tag)] for k in seeds)
            return ((None, heads(ids)),)
        if i < self.code.r:
            return ((None, heads(self.flip(c, i, (t, b, i + 1)))),)
        delta = self.code.table[(self.basis[t] * b, c.k)]
        word = tuple(x ^ y for x, y in zip(c.tag, delta, strict=True))
        ids = tuple(self.ids[Cell((t + 1, IN, i), s, c.k, word)] for s in seeds)
        return ((b, heads(ids)),)

    def key(self, bits: int) -> int:
        """Use a linear embedding of the input bits in the extension field."""
        out = 0
        for j, x in enumerate(self.basis):
            if bits & (1 << j):
                out ^= x
        return out

    def address(self, x: int, role: Role, s: int, k: int) -> int:
        """Compute where a particular prefix would be stored."""
        t, _, i = role
        require(1 << t <= x < 2 << t)
        tag = self.code.tag(self.key(x ^ (1 << t)), s, k, i)
        return self.ids[Cell(role, s, k, tag)]

    def requests(self) -> Rows:
        """Enumerate all logical names only for the small inspection tests."""
        return {
            x: frozenset(
                self.address(x, role, s, k)
                for role in self.roles[x.bit_length() - 1]
                for s, k in product(self.code.seeds, repeat=2)
            )
            for x in range(1, 2 << self.p)
        }
