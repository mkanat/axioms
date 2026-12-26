"""Build the layered prefix formula and ordered resolution refutations.

The formula and the elimination order depend only on the input. A satisfying
assignment is used exclusively by the short proof constructor.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import TYPE_CHECKING

from .check import equal, require
from .resolution import Line, encode, normalize, replay

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .books import Clause, Formula
    from .resolution import CNF

type Point = tuple[int, ...]
type Chain = tuple[tuple[int, ...], tuple[int, ...]]


def row(lits: Iterable[int]) -> Clause:
    """Canonicalize and reject tautologies."""
    c = tuple(sorted(set(lits), key=abs))
    equal(len(set(map(abs, c))), len(c))
    return c


class Proof:
    """Cache available clauses by their actual content."""

    def __init__(self, cnf: CNF) -> None:
        """Index the axioms and start with no derived lines."""
        self.cnf = cnf
        self.inputs = {c: i for i, c in enumerate(cnf, 1)}
        self.lines: list[Line] = []
        self.refs: dict[Clause, int] = {}

    def add(self, line: Line) -> int:
        """Append a line and return its one-based number."""
        if line.row not in self.refs:
            self.lines.append(line)
            self.refs[line.row] = len(self.lines)
        return self.refs[line.row]

    def get(self, c: Clause) -> int:
        """Use an available clause or print a new input line."""
        if c not in self.refs:
            return self.add(Line(self.inputs[c], 0, 0, c))
        return self.refs[c]

    def resolve(self, a: Clause, b: Clause, pivot: int) -> Clause:
        """Infer the resolvent with the specified signed pivot in the first parent."""
        require(pivot in a and -pivot in b, a, b, pivot)
        i, j = self.get(a), self.get(b)
        out = row(x for x in (*a, *b) if abs(x) != abs(pivot))
        if pivot < 0:
            i, j = j, i
        self.add(Line(i, j, abs(pivot), out))
        return out

    def verify(self, order: tuple[int, ...]) -> bytes:
        """Check the serialized proof, including the fixed order in both parents."""
        data = encode(tuple(self.lines))
        lines = replay(self.cnf, data).lines
        rank = {x: i for i, x in enumerate(order)}
        equal(sorted(order), list(range(1, len(order) + 1)))
        for z in lines:
            if z.right:
                for i in (z.left, z.right):
                    c = lines[i - 1].row
                    equal(rank[z.pivot], min(rank[abs(x)] for x in c))
        return data


@dataclass(frozen=True)
class Node:
    """The two copies with a common cell number share no variables."""

    cell: int
    depth: int
    active: int
    bits: tuple[tuple[int, int], ...]
    children: tuple[int, ...]
    lists: tuple[Chain, ...]

    def variables(self) -> tuple[int, ...]:
        """List all variables owned by the node, in elimination order."""
        return (
            *(x for choices, _ in self.lists for x in choices),
            *(x for _, flags in self.lists for x in flags),
            self.active,
            *(x for pair in self.bits for x in pair),
        )


def chain(active: int, spec: Chain) -> list[Clause]:
    """Require at least one true choice under an active guard."""
    choices, flags = spec
    return [
        row((-guard, x, *((flags[i],) if i < len(flags) else ())))
        for i, (guard, x) in enumerate(zip((active, *flags), choices, strict=True))
    ]


def clauses(
    nodes: list[Node],
    menu: tuple[Clause, ...],
    controls: dict[int, bool],
    links: dict[int, int],
    ports: dict[tuple[int, int], int],
) -> CNF:
    """Generate the clauses independently of a proof or truth assignment."""
    result: list[Clause] = [(nodes[0].active,)]
    result.extend((q if present else -q,) for q, present in controls.items())
    result.extend((-child, parent) for child, parent in links.items())
    for u in nodes:
        p = u.active
        for x, y in u.bits:
            result.extend([(-p, x, y), (-p, -x, -y)])
        for b, spec in enumerate(u.lists):
            result.extend(chain(p, spec))
            for j, a in enumerate(spec[0]):
                if not u.children:
                    if controls:
                        result.append((-p, -a, ports.get((p, j + 1), j + 1)))
                    result.extend((-a, u.bits[abs(x) - 1][int(x < 0)]) for x in menu[j])
                    continue
                v = nodes[u.children[j]]
                result.extend([(-p, -a, v.active), (-p, -a, -v.bits[-1][1 - b])])
                result.extend(
                    (-a, -v.bits[i][c], pair[c])
                    for i, pair in enumerate(u.bits)
                    for c in range(2)
                )
    # Number the unit clauses independently of the signs of the controls.
    return tuple(sorted(normalize(result), key=lambda c: (len(c), tuple(map(abs, c)))))


class Prefix:
    """Index a root followed by pairs at each point of each layer."""

    def __init__(
        self,
        source: Formula,
        q: int,
        dimension: int,
        *,
        uniform: bool = False,
        trees: bool = False,
    ) -> None:
        """Construct both copies before emitting clauses."""
        require(
            source.n > 0 and (uniform or source.clauses) and q > 0 and dimension > 0
        )
        self.source = source
        self.menu: tuple[Clause, ...] = source.clauses
        self.controls: dict[int, bool] = {}
        if uniform:
            self.menu = tuple(
                (a * i, b * j, c * k)
                for i, j, k in combinations(range(1, source.n + 1), 3)
                for a, b, c in product((1, -1), repeat=3)
            )
            present = {row(c) for c in source.clauses}
            require(self.menu and present <= set(self.menu))
            self.controls = {i: c in present for i, c in enumerate(self.menu, 1)}
        self.n = len(self.controls)
        points = tuple(product(range(q), repeat=dimension))
        width = len(points)
        self.nodes: list[Node] = []
        for level in range(source.n + 1):
            for h in range(2 * width if level else 1):
                cell = 1 + (level - 1) * width + h // 2 if level else 0
                point = points[h // 2]
                children = tuple(
                    1 + 2 * (level * width + k) + copy
                    for k, y in enumerate(points)
                    if level < source.n and adjacent(point, y)
                    for copy in range(2)
                )
                p = self.fresh()
                bits = tuple((self.fresh(), self.fresh()) for _ in range(level))
                size = len(children) or len(self.menu)
                lists = tuple(
                    (
                        tuple(self.fresh() for _ in range(size)),
                        tuple(self.fresh() for _ in range(size - 1)),
                    )
                    for _ in range(2 if children else 1)
                )
                self.nodes.append(Node(cell, level, p, bits, children, lists))
        self.ports: dict[tuple[int, int], int] = {}
        self.links: dict[int, int] = {}
        self.settings = self.controls.copy()
        if trees:
            require(self.controls)
            self.distribute()
        self.cnf = clauses(self.nodes, self.menu, self.controls, self.links, self.ports)
        self.order = (
            *self.settings,
            *(x for u in reversed(self.nodes) for x in u.variables()),
        )
        self.owner = {x: i for i, u in enumerate(self.nodes) for x in u.variables()}
        self.owner.update(dict.fromkeys(self.settings, 0))

    def distribute(self) -> None:
        """Route each control to the leaves by a separate binary tree."""
        leaves = [u.active for u in self.nodes if not u.children]
        for j, enabled in self.controls.items():
            ids = [j, *(self.fresh() for _ in range(2 * len(leaves) - 2))]
            for i, x in enumerate(ids[1:], 1):
                self.links[x] = ids[(i - 1) // 2]
                self.settings[x] = enabled
            for p, y in zip(leaves, ids[len(leaves) - 1 :], strict=True):
                self.ports[(p, j)] = y

    def fresh(self) -> int:
        """Allocate a private variable."""
        self.n += 1
        return self.n

    def short(self, proof: Proof, witness: int) -> None:
        """Refute by deriving the exclusions in reverse layer order."""
        require(self.source.satisfies(witness))
        for child, parent in self.links.items():
            if not self.settings[parent]:
                proof.resolve(row((-child, parent)), (-parent,), parent)
        ban: dict[int, Clause] = {}
        for i in reversed(range(len(self.nodes))):
            u = self.nodes[i]
            b = ((witness >> u.depth) & 1) if u.children else 0
            spec = u.lists[b]
            steps: list[Clause] = []
            for k, (a, c) in enumerate(
                zip(spec[0], chain(u.active, spec), strict=True)
            ):
                if u.children:
                    j = u.children[k]
                    v = self.nodes[j]
                    old = ban[j]
                    d = proof.resolve(row((-u.active, -a, v.active)), old, v.active)
                    for pos, pair in enumerate(v.bits):
                        wrong = 1 - ((witness >> pos) & 1)
                        x = pair[wrong]
                        if x in d:
                            extra = -u.active if pos == u.depth else u.bits[pos][wrong]
                            d = proof.resolve(d, row((-a, -x, extra)), x)
                elif not self.controls.get(k + 1, True):
                    y = self.ports.get((u.active, k + 1), k + 1)
                    d = proof.resolve(row((-u.active, -a, y)), (-y,), y)
                else:
                    y = next(
                        x
                        for x in self.menu[k]
                        if bool(witness & (1 << (abs(x) - 1))) == (x > 0)
                    )
                    d = row((-a, u.bits[abs(y) - 1][int(y < 0)]))
                steps.append(proof.resolve(c, d, a))
            current = steps[0]
            for flag, step in zip(spec[1], steps[1:], strict=True):
                current = proof.resolve(current, step, flag)
            ban[i] = current
        equal(proof.resolve((self.nodes[0].active,), ban[0], self.nodes[0].active), ())


def adjacent(x: Point, y: Point) -> bool:
    """Move in at most one coordinate, including a stationary step."""
    return sum(a != b for a, b in zip(x, y, strict=True)) <= 1
