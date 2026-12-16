"""Deterministic CNF families for the circuit and proof-search experiments."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from random import Random
from typing import TYPE_CHECKING

from .books import FALSE, FREE, SLOTS, TRUE, Formula

PAIR = 2

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .books import Clause, Pins

type Equations = tuple[tuple[tuple[int, ...], int], ...]


def chain(n: int, *, conflict: bool = True) -> Formula:
    """Make a minimally unsatisfiable path, or the same path without its final unit."""
    rows: list[Clause] = [(1,), *((-i, i + 1) for i in range(1, n))]
    if conflict:
        rows.append((-n,))
    return Formula.padded(n, rows)


def decoys(k: int) -> Formula:
    """Put a short refutation alongside 2^k distinct irrelevant interval resolvents."""
    core = chain(k)
    z = k + 1
    x = 2 * k + 2
    decoy = [(-(z + i), z + i + 1, x + 2 * i + b) for i in range(k) for b in (0, 1)]
    return Formula.padded(4 * k + 1, [*core.clauses, *decoy])


def square() -> Formula:
    """Four sign choices. Their half-integral relaxation is feasible."""
    return Formula.padded(2, [(i, 2 * j) for i, j in product((-1, 1), repeat=2)])


def pairs(k: int) -> Formula:
    """Equalities with first endpoints numbered before all second endpoints."""
    return Formula.padded(
        2 * k, [(s * i, -s * (k + i)) for i in range(1, k + 1) for s in (1, -1)]
    )


def copy(f: Formula) -> Formula:
    """Place two independent copies side by side."""
    return Formula.padded(
        2 * f.n,
        [
            *f.clauses,
            *(tuple(x + f.n if x > 0 else x - f.n for x in row) for row in f.clauses),
        ],
    )


def relabel(f: Formula, seed: int) -> tuple[Formula, tuple[int, ...]]:
    """Return a syntactic renaming, the image of each variable, and shuffled rows."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    new = list(range(1, f.n + 1))
    rng.shuffle(new)
    rows = [tuple(new[abs(x) - 1] * (1 if x > 0 else -1) for x in c) for c in f.clauses]
    rng.shuffle(rows)
    return Formula.padded(f.n, rows), tuple(new)


def define(f: Formula) -> Formula:
    """Replace one occurrence by a fresh equivalent variable, free in comparisons."""
    if not f.clauses:
        raise ValueError("Expected a row")
    a, b, c = f.clauses[0]
    y = f.n + 1
    return Formula.padded(y, [(y, b, c), *f.clauses[1:], (-y, a), (y, -a)])


def grid(side: int) -> Formula:
    """One positive binary clause per nearest-neighbor edge of the square grid."""
    rows: list[Clause] = []
    for i, j in product(range(side), repeat=2):
        v = 1 + i * side + j
        if i + 1 < side:
            rows.append((v, v + side))
        if j + 1 < side:
            rows.append((v, v + 1))
    return Formula.padded(side * side, rows)


def clique(n: int) -> Formula:
    """Complete primal graph. This positive CNF still has a short pin circuit."""
    return Formula.padded(n, combinations(range(1, n + 1), 2))


def multiplex() -> Formula:
    """Output variable 4 equals variable 2 or 3, selected by variable 1."""
    return Formula.padded(4, [(1, 2, -4), (1, -2, 4), (-1, 3, -4), (-1, -3, 4)])


def lift(n: int) -> Formula:
    """Build the all-positive 2-CNF used in the multilinear extension experiment."""
    return Formula.padded(
        2 * n + n * n,
        [
            (u, 2 * n + 1 + n * i + j)
            for i, j in product(range(n), repeat=2)
            for u in (i + 1, n + j + 1)
        ],
    )


def pigeons(holes: int) -> Formula:
    """Place holes+1 pigeons in holes bins. Up to three bins need no new names."""
    if not 1 <= holes <= SLOTS:
        raise ValueError("Small unmodified clauses only")
    sets = [tuple(1 + i * holes + j for j in range(holes)) for i in range(holes + 1)]
    exclusions = [
        (-x[j], -y[j]) for x, y in combinations(sets, 2) for j in range(holes)
    ]
    return Formula.padded(holes * (holes + 1), [*sets, *exclusions])


def random_formula(n: int, m: int, seed: int, *, planted: bool = False) -> Formula:
    """Choose three different variables per clause, optionally satisfying one model."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    model = rng.getrandbits(n)
    rows: list[Clause] = []
    while len(rows) < m:
        row = tuple(x * rng.choice((-1, 1)) for x in rng.sample(range(1, n + 1), 3))
        if not planted or any(
            bool(model & (1 << (abs(x) - 1))) == (x > 0) for x in row
        ):
            rows.append(row)
    return Formula.padded(n, rows)


def affine(n: int, equations: Equations) -> Formula:
    """Exclude every wrong parity of each local equation, including pinned flags."""
    rows: list[Clause] = []
    for indices, rhs in equations:
        rows.extend(
            tuple(-k if b else k for k, b in zip(indices, v, strict=True))
            for v in product((0, 1), repeat=len(indices))
            if sum(v) % 2 != rhs
        )
    return Formula.padded(n, rows)


def parity(n: int) -> tuple[Formula, Equations]:
    """Use names n+1 through 2n-1 for prefix parities of lengths 2 through n."""
    if n < PAIR:
        raise ValueError("Need two or more inputs")
    equations: Equations = (
        *(((1 if i == PAIR else n + i - 2, i, n + i - 1), 0) for i in range(2, n + 1)),
        ((2 * n - 1,), 1),
    )
    return affine(2 * n - 1, equations), equations


def tseitin(edges: Iterable[tuple[int, int]]) -> tuple[Formula, Equations]:
    """Assign odd charge to just the least vertex of a subcubic graph."""
    inc: dict[int, list[int]] = {}
    n = 0
    for n, (i, j) in enumerate(edges, 1):
        if i == j:
            raise ValueError("No loops")
        inc.setdefault(i, []).append(n)
        inc.setdefault(j, []).append(n)
    equations: Equations = tuple(
        (tuple(inc[v]), int(v == min(inc))) for v in sorted(inc)
    )
    return affine(n, equations), equations


def petersen() -> tuple[Formula, Equations]:
    """Odd charge on the ten-vertex Petersen graph."""
    edges = [(i, (i + 1) % 5) for i in range(5)]
    edges += [(i, i + 5) for i in range(5)]
    edges += [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    return tseitin(edges)


@dataclass
class Definitions:
    """Append a fresh name after each binary operation, using exact equivalences."""

    n: int
    clauses: list[Clause]

    def gate(self, a: int, b: int, *, conjunction: bool) -> int:
        """Use negated inputs and De Morgan for OR."""
        self.n += 1
        y = self.n
        if not conjunction:
            a, b, y = -a, -b, -y
        self.clauses.extend([(-y, a), (-y, b), (y, -a, -b)])
        return self.n

    def either(self, args: Iterable[int]) -> int:
        """Chain nonempty disjunctions."""
        it = iter(args)
        root = next(it)
        for a in it:
            root = self.gate(root, a, conjunction=False)
        return root


def universal(n: int, m: int) -> Formula:
    """One formula per shape. A one-hot vector of 2n pins selects each literal.

    The verifier ORs the enabled literals. Only the restriction to canonical
    one-hot settings of the selector pins is used in the reduction.
    """
    if n < 1 or m < 0:
        raise ValueError("Expected at least one target")
    d = Definitions(n + 6 * m * n, [])
    for j in range(m):
        results = []
        for s in range(3):
            start = n + (3 * j + s) * 2 * n + 1
            choices = [
                d.gate(start + k, (1 if k % 2 else -1) * (1 + k // 2), conjunction=True)
                for k in range(2 * n)
            ]
            results.append(d.either(choices))
        d.clauses.append(tuple(results))
    return Formula.padded(d.n, d.clauses)


def program(f: Formula, u: Formula) -> Pins:
    """Pin only the literal selection arrays of the universal verifier."""
    masks = [FREE] * f.n
    for row in f.clauses:
        for x in row:
            pos = 2 * (abs(x) - 1) + int(x > 0)
            masks.extend(TRUE if i == pos else FALSE for i in range(2 * f.n))
    if len(masks) > u.n:
        raise ValueError("Wrong verifier dimensions")
    return (*masks, *([FREE] * (u.n - len(masks))))
