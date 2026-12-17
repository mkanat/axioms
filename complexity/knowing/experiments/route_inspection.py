"""Read a satisfying assignment of the source or a model of the proposed set of clauses."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .check import equal, require
from .prefix_proofs import row
from .reserve_positions import Registry
from .route_formula import holds, literal
from .route_network import END, IN, ROOT_NODE, child, parent

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .books import Clause
    from .prefix_proofs import Proof
    from .regular_proofs import Regular
    from .route_formula import Assignment, Routed, Site
    from .route_network import Role


def project(h: Regular, clauses: Iterable[Clause]) -> set[Clause]:
    """Apply the master and constant substitution, ignoring every permanent truth."""
    out: set[Clause] = set()
    for c in clauses:
        if any(holds(x, h.private) for x in c if abs(x) in h.private):
            continue
        base = {literal(h.master[abs(x)], x > 0) for x in c if abs(x) in h.master}
        if not any(-x in base for x in base):
            out.add(row(base))
    require(out <= set(h.g.cnf))
    return out


def fill(v: Site, bits: int, picks: tuple[int, ...], values: Assignment) -> None:
    """Assign a surviving row. An empty tuple of choices means idle."""
    values[v.enabled] = True
    values[v.live] = bool(picks)
    for j, x in enumerate(v.bits):
        values[x] = bool(bits & (1 << j))
    for g in v.gates:
        values[g.out] = bool(sum(values[x] for x in g.inputs) % 2)
    for (choices, flags), pick in zip(
        v.lists, picks or (-1,) * len(v.lists), strict=True
    ):
        values.update({x: i == pick for i, x in enumerate(choices)})
        values.update({z: i < pick for i, z in enumerate(flags)})


class Reader:
    """Work with a direct scan of the request sets in the small fixtures."""

    def __init__(self, g: Routed, settings: dict[int, int]) -> None:
        """Reserve the empty prefix before looking at any cells."""
        self.g = g
        self.settings = settings
        self.split: dict[int, list[tuple[int, int, int]]] = {}
        for _, right, z in g.split.values():
            b, c = (x for x in right if x != -z)
            self.split.setdefault(g.owners[z] // 2, []).append((z, b, c))
        rows = g.graph.requests()
        # In these fixtures there are two seeds and disjoint neighborhoods.
        # With one lost location per word the majority condition always holds.
        equal(sum(map(len, rows.values())), len(set[int]().union(*rows.values())))
        self.book = Registry(rows, len(rows[1]) - 1, 1)
        self.book.serve(1)

    def inspect(self, cells: Iterable[int]) -> None:
        """Remember the endpoints for every returned owner, including unused slots."""
        for y in cells:
            x = self.book.inspect(y)
            if x is not None:
                for a in self.g.graph.cells[y].endpoints(x, self.g.graph.p):
                    self.book.serve(a)

    def retain(self, cells: set[int]) -> None:
        """Keep only the bundles that determine current answers."""
        need = {1}
        for y in cells:
            if y in self.book.owner:
                need.update(
                    self.g.graph.cells[y].endpoints(self.book.owner[y], self.g.graph.p)
                )
        self.book.trim(cells, need)
        require(len(need) <= 1 + 3 * len(cells))

    def options(self, x: int) -> tuple[int, tuple[int, ...]]:
        """Choose a first seed that preserves a majority for every incident edge."""
        graph = self.g.graph
        seeds = graph.code.seeds
        roles = graph.roles[x.bit_length() - 1]
        for s in seeds:
            ok = tuple(
                k
                for k in seeds
                if all(
                    graph.address(x, role, s, k) in self.book.bundles[x]
                    for role in roles
                )
            )
            if 2 * len(ok) > len(seeds):
                return s, ok
        raise ArithmeticError("No seed reaches a majority")

    def locate(self, x: int, role: Role) -> int:
        """Use the same bridge seed on both halves, regardless of request order."""
        graph = self.g.graph
        s, options = self.options(x)
        _, b, _ = role
        if b == END:
            k = options[0]
        else:
            adj = parent(x) if b == IN else child(x, b)
            k = min(set(options).intersection(self.options(adj)[1]))
        return graph.address(x, role, s, k)

    def follow(self, x: int, role: Role) -> tuple[int, ...]:
        """Compute the next position for each challenge of a live row."""
        t, b, i = role
        if b == END:
            return tuple(self.locate(x, (t, z, 0)) for z in (0, 1))
        if b == IN:
            return (self.locate(x, (t, IN, i - 1) if i else (t, END, 0)),)
        if i == self.g.graph.code.r:
            return (self.locate(child(x, b), (t + 1, IN, i)),)
        return (self.locate(x, (t, b, i + 1)),)

    def copy(self, y: int) -> int:
        """Read the first fair bit of a position's setting."""
        return 2 * y + (self.settings[y] & 1)

    def indices(self, y: int, dest: tuple[int, ...]) -> tuple[int, ...]:
        """Look up the chosen child in the actual list in the formula."""
        return tuple(
            cells.index(self.copy(z))
            for (_, cells), z in zip(self.g.graph.arcs[y], dest, strict=True)
        )

    def leaf(self, bits: int) -> tuple[int, ...]:
        """Find a falsified present clause, or report no such index."""
        for j, c in enumerate(self.g.menu.clauses):
            if (self.g.present & (1 << j)) and all(
                bool(bits & (1 << (abs(x) - 1))) != (x > 0) for x in c
            ):
                return (j,)
        return ()

    def assign(self) -> Assignment | int:
        """Return a partial model or a witness as soon as leaf selection fails."""
        values = self.g.controls.copy()
        start = self.locate(1, (0, END, 0))
        fill(self.g.start, 0, self.indices(ROOT_NODE, (start,)), values)
        for y in sorted(self.book.watched):
            disabled = self.g.nodes[self.copy(y) ^ 1]
            values.update(dict.fromkeys(disabled.order(), bool(self.settings[y] & 2)))
            values[disabled.enabled] = False
            v = self.g.nodes[self.copy(y)]
            c = self.g.graph.cells[y]
            x = self.book.owner.get(y)
            if x is None or self.locate(x, c.role) != y:
                fill(v, 0, (), values)
                continue
            bits = x ^ (1 << len(v.bits))
            if self.g.graph.arcs[y]:
                picks = self.indices(y, self.follow(x, c.role))
            else:
                picks = self.leaf(bits)
                if not picks:
                    require(self.g.satisfies(bits))
                    return bits
            fill(v, bits, picks, values)
        for y in [ROOT_NODE, *self.book.watched]:
            for z, b, c in self.split.get(y, []):
                active = values[self.g.nodes[self.g.owners[z]].enabled]
                values[z] = holds(b, values) or (active and holds(c, values))
        return values

    def cells(self, clauses: Iterable[Clause]) -> set[int]:
        """Collect just the non-root cells of some clauses."""
        cells = {self.g.owners[abs(x)] // 2 for c in clauses for x in c}
        cells.discard(ROOT_NODE)
        return cells

    def read(self, clauses: set[Clause]) -> Assignment | int:
        """Use only the proposed input clauses, with no proof lines or witness."""
        self.inspect(sorted(self.cells(clauses)))
        result = self.assign()
        if isinstance(result, dict):
            require(all(any(holds(x, result) for x in c) for c in clauses))
        return result

    def walk(self, proof: Proof) -> tuple[int, int]:
        """Work back through a checked refutation, forgetting cells at each step."""
        current = len(proof.lines)
        peak = 0
        while current:
            z = proof.lines[current - 1]
            require(z.right)
            a, b = (proof.lines[i - 1].row for i in (z.left, z.right))
            self.inspect(sorted(self.cells((a, b))))
            peak = max(peak, len(self.book.watched))
            values = self.assign()
            if isinstance(values, int):
                return values, peak
            require(not any(holds(x, values) for x in z.row))
            current = z.right if any(holds(x, values) for x in a) else z.left
            parent_line = proof.lines[current - 1].row
            require(not any(holds(x, values) for x in parent_line))
            self.retain(self.cells([parent_line]))
        raise ArithmeticError("The walk ran out of premises")
