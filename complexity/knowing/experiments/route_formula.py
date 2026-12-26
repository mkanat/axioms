"""Build guarded clauses on the physical routing network, without using a witness."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import TYPE_CHECKING

from .check import equal, require
from .prefix_proofs import row
from .route_network import ROOT_NODE, heads

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .books import Clause, Formula
    from .route_network import Network

type Chain = tuple[tuple[int, ...], tuple[int, ...]]
type Assignment = dict[int, bool]
TRIPLE = 3


def literal(var: int, value: int) -> int:
    """Return the literal made true when var holds value."""
    return var if value else -var


def holds(x: int, values: Assignment) -> bool:
    """Read a signed literal."""
    return values[abs(x)] == (x > 0)


@dataclass(frozen=True, slots=True)
class Gate:
    """Compute parity of zero, one or two wires."""

    inputs: tuple[int, ...]
    out: int

    def reason(self, bits: tuple[int, ...]) -> Clause:
        """Give the truth table clause active under the specified input."""
        return (
            literal(self.out, sum(bits) % 2),
            *(-literal(x, b) for x, b in zip(self.inputs, bits, strict=True)),
        )


@dataclass(slots=True)
class Site:
    """Local variable names for one copy of a position."""

    enabled: int
    live: int
    bits: tuple[int, ...]
    gates: list[Gate] = field(default_factory=list)
    tests: list[int] = field(default_factory=list)
    private: tuple[int, ...] = ()
    lists: list[Chain] = field(default_factory=list)

    def order(self) -> Iterator[int]:
        """Order gates topologically, leaving the prefix bits until last."""
        for choices, flags in self.lists:
            yield from choices
            yield from flags
        for g in self.gates:
            yield g.out
        yield self.enabled
        yield self.live
        yield from self.bits
        yield from self.private


def links(v: Site, u: Site, add: int | None) -> Iterator[Clause]:
    """List implications for a route. The first literal belongs to the next row."""
    yield (u.enabled,)
    yield (u.live,)
    for i, x in enumerate(v.bits):
        yield (-u.bits[i], x)
        yield (u.bits[i], -x)
    if add is not None:
        yield (literal(u.bits[-1], add),)


def chain(v: Site, spec: Chain) -> Iterator[Clause]:
    """Give the list clauses before adding the enable guard."""
    choices, flags = spec
    for i, (a, z) in enumerate(zip(choices, (v.live, *flags), strict=True)):
        yield (-z, a, *flags[i : i + 1])


class Routed:
    """Store both the guarded triples and the decomposition of each longer clause."""

    def __init__(
        self, graph: Network, menu: Formula, present: int, *, extra_bits: int = 0
    ) -> None:
        """Use exactly the same ordering and structure for every subset of the menu."""
        self.graph = graph
        self.menu = menu
        self.present = present
        equal(graph.p + extra_bits, menu.n)
        self.owners: dict[int, int] = {}
        self.nodes: dict[int, Site] = {}
        self.split: dict[Clause, tuple[Clause, Clause, int]] = {}
        self.slots: list[Clause] = []
        self.controls: Assignment = {}
        self.up: dict[int, int] = {}
        self.guard: dict[tuple[int, int], int] = {}
        self.switches: set[int] = set()
        self.start = self.site(ROOT_NODE, 0)
        for i in heads(graph.sites):
            self.site(i, graph.cells[i // 2].role[0])
        leaves = tuple(i for i in self.nodes if not graph.arcs[i // 2])
        for j in range(len(menu.clauses)):
            self.tree(j, leaves)
        self.slots.extend([(self.start.enabled,), (self.start.live,)])
        for i, v in self.nodes.items():
            if i != ROOT_NODE:
                self.test(i, v)
            arcs = graph.arcs[i // 2]
            if not arcs:
                self.leaf(i, v)
            for add, targets in arcs:
                choices = self.choices(i, v, len(targets))
                for a, target in zip(choices, targets, strict=True):
                    for c in links(v, self.nodes[target], add):
                        self.conditional(v, (*c, -a))
        self.cnf = tuple(dict.fromkeys(self.slots))
        self.n = len(self.owners)
        self.order = (
            *(z for _, _, z in self.split.values()),
            *self.controls,
            *(x for v in reversed(self.nodes.values()) for x in v.order()),
        )
        equal(len(self.order), self.n)

    def fresh(self, i: int) -> int:
        """Allocate the next variable number."""
        x = len(self.owners) + 1
        self.owners[x] = i
        return x

    def site(self, i: int, depth: int) -> Site:
        """Give one row a prefix field of exactly the required length."""
        v = Site(
            self.fresh(i), self.fresh(i), tuple(self.fresh(i) for _ in range(depth))
        )
        self.nodes[i] = v
        return v

    def tree(self, j: int, leaves: tuple[int, ...], parent: int = 0) -> None:
        """Share a unit switch through child-to-parent implications."""
        x = self.fresh(ROOT_NODE)
        self.controls[x] = bool(self.present & (1 << j))
        if parent:
            self.up[x] = parent
            self.slots.append(row((-x, parent)))
        else:
            self.switches.add(x)
            self.slots.append((literal(x, self.controls[x]),))
        if len(leaves) == 1:
            self.guard[(leaves[0], j)] = x
        else:
            mid = len(leaves) // 2
            self.tree(j, leaves[:mid], x)
            self.tree(j, leaves[mid:], x)

    def conditional(self, v: Site, c: Clause) -> None:
        """Split after the only possible external literal, using a private variable."""
        full = row((-v.enabled, *c))
        if len(full) <= TRIPLE:
            self.slots.append(full)
        else:
            a, b, d = c
            i = self.owners[v.enabled]
            equal(self.owners[abs(b)], i)
            equal(self.owners[abs(d)], i)
            z = self.fresh(i)
            left, right = row((-v.enabled, a, z)), row((-z, b, d))
            self.split[full] = left, right, z
            self.slots.extend((left, right))

    def gate(self, i: int, v: Site, names: tuple[int, ...]) -> int:
        """Guard every truth table clause by the enable variable."""
        g = Gate(names, self.fresh(i))
        v.gates.append(g)
        for pattern in product((0, 1), repeat=len(names)):
            self.conditional(v, g.reason(pattern))
        return g.out

    def test(self, i: int, v: Site) -> None:
        """Test a fixed location by a linear circuit on the stored prefix."""
        c = self.graph.cells[i // 2]
        code = self.graph.code
        words = [
            code.tag(a, c.s, c.k, c.role[2]) for a in self.graph.basis[: len(v.bits)]
        ]
        for j, want in enumerate(c.tag):
            for bit in range(max(code.seeds).bit_length()):
                mask = 1 << bit
                names = tuple(
                    x for x, z in zip(v.bits, words, strict=True) if z[j] & mask
                )
                if not names and not (want & mask):
                    continue
                y = self.gate(i, v, names[:1])
                for x in names[1:]:
                    y = self.gate(i, v, (y, x))
                ok = literal(y, want & mask)
                v.tests.append(ok)
                self.conditional(v, (-v.live, ok))

    def choices(self, i: int, v: Site, count: int) -> tuple[int, ...]:
        """Add one choice chain."""
        require(count > 0)
        names = tuple(self.fresh(i) for _ in range(count))
        flags = tuple(self.fresh(i) for _ in range(count - 1))
        v.lists.append((names, flags))
        for c in chain(v, (names, flags)):
            self.conditional(v, c)
        return names

    def leaf(self, i: int, v: Site) -> None:
        """Require every selected entry to be present and all its literals false."""
        choices = self.choices(i, v, len(self.menu.clauses))
        for j, (a, c) in enumerate(zip(choices, self.menu.clauses, strict=True)):
            self.conditional(v, (self.guard[(i, j)], -a))
            for x in c:
                self.conditional(v, (literal(v.bits[abs(x) - 1], x < 0), -a))

    def satisfies(self, bits: int) -> bool:
        """Evaluate just the enabled menu entries."""
        return all(
            not self.present & (1 << j)
            or any(bool(bits & (1 << (abs(x) - 1))) == (x > 0) for x in c)
            for j, c in enumerate(self.menu.clauses)
        )
