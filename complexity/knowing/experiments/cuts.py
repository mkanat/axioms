"""Exact rational cut ranks, best orders and shared Boolean circuits at tiny sizes."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from typing import TYPE_CHECKING

from .books import FALSE, FREE, TRUE, truth

if TYPE_CHECKING:
    from .books import Formula

type BitGate = tuple[str, int, int, int]
type Matrix = tuple[tuple[int, ...], ...]
type Outputs = frozenset[int]


def _allowed(solutions: tuple[int, ...], indices: list[int]) -> list[int]:
    """For each partial request give the bit set of compatible total witnesses."""
    full = (1 << len(solutions)) - 1
    masks = [full]
    for i in indices:
        yes = sum(1 << j for j, b in enumerate(solutions) if b & (1 << i))
        masks = [p & q for p in masks for q in (full ^ yes, yes, full)]
    return masks


def matrix(f: Formula, left: int) -> Matrix:
    """Evaluate every legal pin vector, putting variables in left on the row axis."""
    solutions = f.solutions()
    x = _allowed(solutions, [i for i in range(f.n) if left & (1 << i)])
    y = _allowed(solutions, [i for i in range(f.n) if not left & (1 << i)])
    return tuple(tuple(int(bool(a & b)) for b in y) for a in x)


def rank(rows: Matrix) -> int:
    """Do exact elimination over the rationals."""
    basis: dict[int, list[Fraction]] = {}
    for row in rows:
        work = list(map(Fraction, row))
        for j, entry in enumerate(work):
            if not entry:
                continue
            if j not in basis:
                basis[j] = [v / entry for v in work]
                break
            for k, other in enumerate(basis[j]):
                work[k] -= entry * other
    return len(basis)


def best_order(f: Formula) -> tuple[int, tuple[int, ...]]:
    """Minimize the largest number of distinct residuals over all variable orders."""
    cost: dict[int, tuple[int, tuple[int, ...]]] = {0: (1, ())}
    for cut in range(1, 1 << f.n):
        width = len(set(matrix(f, cut)))
        options = []
        for i in range(f.n):
            if cut & (1 << i):
                before, order = cost[cut ^ (1 << i)]
                options.append((max(before, width), (*order, i + 1)))
        cost[cut] = min(options)
    return cost[(1 << f.n) - 1]


def inputs(n: int) -> tuple[int, ...]:
    """Represent each truth table by an integer, least assignment first."""
    return tuple(sum(1 << a for a in range(1 << n) if a & (1 << i)) for i in range(n))


def restrictions(n: int, target: int) -> Outputs:
    """All individual one-coordinate slices, lifted to the original n-bit domain."""
    return frozenset(
        sum(((target >> ((a & ~(1 << i)) | (v << i))) & 1) << a for a in range(1 << n))
        for i, v in product(range(n), (0, 1))
    )


@dataclass(frozen=True)
class Optimum:
    """A shortest list of additional truth tables, with their generating gates."""

    gates: tuple[BitGate, ...]
    states: int


def check(n: int, goal: Outputs, gates: tuple[BitGate, ...]) -> bool:
    """Recompute each output bit by bit, checking topological order."""
    full = (1 << (1 << n)) - 1
    available = {0, full, *inputs(n)}
    for op, x, y, z in gates:
        if x not in available or y not in available or z in available:
            return False
        for i in range(1 << n):
            a, b, c = (bool(v & (1 << i)) for v in (x, y, z))
            expected = {"&": a and b, "|": a or b, "~": not a}
            if expected[op] != c:
                return False
        available.add(z)
    return goal <= available


def optimum(n: int, goal: Outputs, limit: int) -> Optimum | None:
    """Use iterative deepening over sets of available functions. Reuse costs nothing."""
    full = (1 << (1 << n)) - 1
    if any(not 0 <= x <= full for x in goal):
        raise ValueError("Invalid truth table")
    start = frozenset((0, full, *inputs(n)))
    path: list[BitGate] = []
    spent: dict[Outputs, int] = {}
    states = 0

    def search(known: Outputs, remaining: int) -> bool:
        nonlocal states
        states += 1
        missing = goal - known
        if not missing:
            return True
        if len(missing) > remaining or spent.get(known, -1) >= remaining:
            return False
        add: dict[int, BitGate] = {}
        for x in sorted(known):
            add[full ^ x] = ("~", x, x, full ^ x)
        for a, b in combinations(sorted(known), 2):
            add[a | b] = ("|", a, b, a | b)
            add[a & b] = ("&", a, b, a & b)
        fresh = set(add) - known
        if len(missing) == remaining:
            fresh &= missing
        for z in sorted(fresh, key=lambda x: (x not in missing, x)):
            path.append(add[z])
            if search(known | {z}, remaining - 1):
                return True
            path.pop()
        spent[known] = remaining
        return False

    for depth in range(len(goal - start), limit + 1):
        if search(start, depth):
            if not check(n, goal, tuple(path)):
                raise ArithmeticError("Gate replay failed")
            return Optimum(tuple(path), states)
    return None


def trial(n: int, target: int) -> dict[str, Optimum]:
    """Compare producing one function, all its restrictions and their joint cost."""
    rows = restrictions(n, target)
    single = frozenset((target,))
    goals = {"target": single, "cuts": rows, "joint": rows | single}
    goals.update({f"only:{v}": frozenset((v,)) for v in sorted(rows)})
    runs = {}
    for name, goal in goals.items():
        result = optimum(n, goal, 8)
        if result is None:
            raise ArithmeticError("Search budget exhausted")
        runs[name] = result
    return runs


def permission_table(f: Formula) -> int:
    """Use the whole function of 2n permission bits, including illegal codes."""
    answers = f.solutions()
    return sum(
        int(truth(answers, tuple((w >> (2 * i)) & FREE for i in range(f.n)))) << w
        for w in range(1 << (2 * f.n))
    )


def target_slices(f: Formula, table: int) -> Outputs:
    """Fix one whole pin, keeping both of its bits together."""
    return frozenset(
        sum(
            ((table >> ((w & ~(FREE << (2 * i))) | (mask << (2 * i)))) & 1) << w
            for w in range(1 << (2 * f.n))
        )
        for i, mask in product(range(f.n), (FALSE, TRUE, FREE))
    )
