"""Exact inference by incremental linear arithmetic for balanced comparisons.

A question balances if it ties when every Entity pair is equally far apart.
Consequently a common shift of all squared distances preserves every answer.
For any real scores s_ij we can draw the shifted scores: take a Gram matrix
with entries -s_ij/2 off the diagonal and a large common diagonal L. Strict
diagonal dominance makes it positive definite, and distances squared are
s_ij + 2L. Thus we can use unrestricted real variables for the scores when
the facts and target all balance.
"""

from __future__ import annotations

from collections import Counter
from graphlib import TopologicalSorter
from importlib import import_module
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

z3 = import_module("z3")

type Participant = int | tuple[Participant, Participant]
type Fact = tuple[Participant, Participant, Participant, int]
type Pair = tuple[int, int]
type Row = dict[Pair, int]


def _pair(a: int, b: int) -> Pair:
    return (a, b) if a < b else (b, a)


def _weights(p: Participant) -> tuple[Counter[int], int]:
    """Count contributions using the smallest common power of two by depth."""
    pending = [(p, 1)]
    leaves: list[tuple[int, int]] = []
    denominator = 1
    while pending:
        participant, divisor = pending.pop()
        if isinstance(participant, int):
            leaves.append((participant, divisor))
            denominator = max(divisor, denominator)
        else:
            pending.extend((part, 2 * divisor) for part in participant)
    weights: Counter[int] = Counter()
    for entity, divisor in leaves:
        weights[entity] += denominator // divisor
    return weights, denominator


def _expand(p: Participant, x: Participant, y: Participant) -> Row:
    """Expand (x-y) dot (x+y-2p) up to a common positive factor."""
    if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
        return {_pair(p, x): 1, _pair(p, y): -1}
    subject, a = _weights(p)
    first, b = _weights(x)
    second, c = _weights(y)
    scale = max(a, b, c)
    u: dict[int, int] = {}
    v: dict[int, int] = {}
    for i in subject.keys() | first.keys() | second.keys():
        f = first[i] * (scale // b)
        s = second[i] * (scale // c)
        u[i] = f - s
        v[i] = f + s - 2 * subject[i] * (scale // a)

    # Both coefficient lists sum to zero, so summing u_i v_j times
    # ||i-j||² cancels the individual norms and leaves -2 times the dot.
    row: Row = {}
    for i, delta in u.items():
        if delta:
            for j, weight in v.items():
                if i != j and weight:
                    pair = _pair(i, j)
                    row[pair] = row.get(pair, 0) - delta * weight
    if sum(row.values()):
        raise ValueError("Unbalanced comparison requires geometric inference")
    return {p: value for p, value in row.items() if value}


def _ranks(facts: Sequence[Fact]) -> dict[Pair, int]:
    """Center the simplex at a feasible point when all facts concern Entities."""
    ties: dict[Pair, list[Pair]] = {}
    edges: list[tuple[Pair, Pair]] = []
    for p, x, y, sign in facts:
        if not (isinstance(p, int) and isinstance(x, int) and isinstance(y, int)):
            return {}
        left, right = _pair(p, x), _pair(p, y)
        if sign:
            edges.append((left, right) if sign < 0 else (right, left))
        else:
            ties.setdefault(left, []).append(right)
            ties.setdefault(right, []).append(left)

    group: dict[Pair, Pair] = {}
    for root in ties:
        if root not in group:
            group[root] = root
            pending = [root]
            while pending:
                for pair in ties[pending.pop()]:
                    if pair not in group:
                        group[pair] = root
                        pending.append(pair)

    graph: TopologicalSorter[Pair] = TopologicalSorter()
    for shorter, longer in edges:
        graph.add(group.get(longer, longer), group.get(shorter, shorter))
    ranks = {pair: rank for rank, pair in enumerate(graph.static_order())}
    ranks.update({pair: ranks.get(root, 0) for pair, root in group.items()})
    return ranks


class Linear:
    """Ask Z3 about both strict preferences over a consistent balanced record."""

    def __init__(self, facts: Sequence[Fact]) -> None:
        """Compile the record once and reuse the simplex tableau across queries."""
        self._solver = z3.SolverFor("QF_LRA")
        self._base = _ranks(facts)
        self._names: dict[Pair, str] = {}
        lines: list[str] = []
        for p, x, y, sign in facts:
            terms: list[str] = []
            offset = 0
            for pair, coefficient in _expand(p, x, y).items():
                if pair not in self._names:
                    name = f"d{len(self._names)}"
                    self._names[pair] = name
                    lines.append(f"(declare-const {name} Real)")
                terms.append(f"(* {coefficient} {self._names[pair]})")
                offset += coefficient * self._base.get(pair, 0)
            relation = {-1: "<", 0: "=", 1: ">"}[sign]
            lines.append(f"(assert ({relation} (+ {offset} {' '.join(terms)}) 0))")
        self._solver.from_string("\n".join(lines))

    def _possible(self, condition: object) -> bool:
        self._solver.push()
        try:
            self._solver.add(condition)
            result = self._solver.check()
            if result == z3.unknown:
                raise RuntimeError(self._solver.reason_unknown())
            return bool(result == z3.sat)
        finally:
            self._solver.pop()

    def answer(
        self, subject: Participant, first: Participant, second: Participant
    ) -> frozenset[int]:
        """Return all possible signs, including equality whenever unforced."""
        terms: list[object] = []
        offset = 0
        for pair, coefficient in _expand(subject, first, second).items():
            if pair not in self._names:
                # An unconstrained score can take the expression to any value.
                return frozenset({-1, 0, 1})
            terms.append(coefficient * z3.Real(self._names[pair]))
            offset += coefficient * self._base.get(pair, 0)
        if not terms:
            return frozenset({0})
        difference = z3.Sum(terms) + offset
        negative = self._possible(difference < 0)
        positive = self._possible(difference > 0)
        # Both signs imply a tie by interpolation. A tie and one strict sign
        # imply the other sign by extrapolating slightly past the tie, since
        # all constraints besides equalities are strict.
        if negative and positive:
            return frozenset({-1, 0, 1})
        return frozenset({int(positive) - int(negative)})
