"""Give each final row its own counterexample bits and mark slots by word."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from .check import equal, require
from .prefix_proofs import row
from .route_formula import Routed, literal
from .route_network import ROOT_NODE

if TYPE_CHECKING:
    from .books import Clause, Formula
    from .route_formula import Site
    from .route_network import Network


class LocalExamples(Routed):
    """An active final word x needs a private z satisfying the selected clauses."""

    def __init__(self, graph: Network, menu: Formula, absent: int) -> None:
        """Set controls on the regular tree. A false control enforces its clause."""
        self.local: dict[int, set[int]] = {}
        self.checks: dict[int, set[int]] = {}
        super().__init__(graph, menu, absent, extra_bits=menu.n - graph.p)
        equal(self.cnf, tuple(self.slots))
        self.indices = {c: i for i, c in enumerate(self.cnf)}

    @override
    def conditional(self, v: Site, c: Clause) -> None:
        """Record the slot numbers of local inputs, counting both halves of a split."""
        first = len(self.slots)
        super().conditional(v, c)
        self.local.setdefault(self.owners[v.enabled], set()).update(
            range(first, len(self.slots))
        )

    @override
    def leaf(self, i: int, v: Site) -> None:
        """Use three guarded constraints per counterexample clause."""
        start = len(self.slots)
        m = len(self.menu.clauses)
        v.private = tuple(
            self.fresh(i) for _ in range(self.menu.n - self.graph.p + 2 * m)
        )
        bits = (*v.bits, *v.private[: -2 * m])
        equal(len(bits), self.menu.n)
        for j, c in enumerate(self.menu.clauses):
            a, b, d = (literal(bits[abs(x) - 1], x > 0) for x in c)
            t, u = v.private[-2 * m + 2 * j :][:2]
            self.conditional(v, (self.guard[(i, j)], -v.live, t))
            self.conditional(v, (-t, a, u))
            self.conditional(v, (-u, b, d))
        self.checks[i] = set(range(start, len(self.slots)))
        self.local[i].difference_update(self.checks[i])

    def example(self, bits: int, z: int) -> bool:
        """Compute the independent semantic predicate on the two words."""
        word = bits | (z << self.graph.p)
        return all(
            self.present & (1 << j)
            or any(bool(word & (1 << (abs(x) - 1))) == (x > 0) for x in c)
            for j, c in enumerate(self.menu.clauses)
        )

    def winners(self) -> set[int]:
        """Exhaust the tiny sources only, independently of the reduction."""
        return {
            x
            for x in range(1 << self.graph.p)
            if not any(
                self.example(x, z) for z in range(1 << (self.menu.n - self.graph.p))
            )
        }

    def controls_for(self, i: int) -> set[int]:
        """Include every path, even for absent clauses, to keep the slot set fixed."""
        out: set[int] = set()
        for j in range(len(self.menu.clauses)):
            x = self.guard[(i, j)]
            while x in self.up:
                y = self.up[x]
                out.add(self.indices[row((-x, y))])
                x = y
            out.add(self.indices[(literal(x, self.controls[x]),)])
        return out

    def support(self, bits: int) -> set[int]:
        """Visit valid addresses and their neighbors, stopping at mismatched tags."""
        out = {self.indices[(self.start.enabled,)], self.indices[(self.start.live,)]}
        pending = {ROOT_NODE}
        while pending:
            more: set[int] = set()
            for i in pending:
                out.update(self.local[i])
                depth = len(self.nodes[i].bits)
                if i != ROOT_NODE:
                    h = self.graph.cells[i // 2]
                    x = (bits & ((1 << depth) - 1)) | (1 << depth)
                    if self.graph.address(x, h.role, h.s, h.k) != i // 2:
                        continue
                arcs = self.graph.arcs[i // 2]
                if arcs:
                    k = (bits >> depth) & 1 if len(arcs) > 1 else 0
                    more.update(arcs[k][1])
                else:
                    out.update(self.checks[i])
                    out.update(self.controls_for(i))
            pending = more
        require(out <= set(range(len(self.cnf))))
        return out

    def labels(self, indices: set[int]) -> set[int]:
        """Recover the possible words where the selected leaf tests can matter.

        In the finite fixture all address lists at a depth are disjoint.
        """
        words: set[int] = set()
        for i, checks in self.checks.items():
            if indices.isdisjoint(checks):
                continue
            c = self.graph.cells[i // 2]
            ids = [
                x
                for x in range(1 << self.graph.p)
                if self.graph.address(x | (1 << self.graph.p), c.role, c.s, c.k)
                == i // 2
            ]
            require(len(ids) <= 1)
            words.update(ids)
        return words
