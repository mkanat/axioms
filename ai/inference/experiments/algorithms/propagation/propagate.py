"""Share partial and forced answers across every legal member comparison.

For fixed alternatives the sign at a pair is the sign of the sum at its
members. Opposite strict signs allow any sum sign. Narrow all three sets
using just this rule and paths in the supplied graph. A surviving sign
need not have a global drawing, so only singleton results answer questions.
"""

from __future__ import annotations

from itertools import product
from math import gcd
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.propagation.relations import Relations

type Shares = tuple[tuple[int, int], ...]
type Signs = frozenset[int]
type Rule = tuple[Query, Query, Query]

_ALL = frozenset((-1, 0, 1))
_DOMAINS = (
    _ALL,
    *[frozenset((v,)) for v in _ALL],
    frozenset((-1, 0)),
    frozenset((0, 1)),
)
_VALID = [
    (s, a, b) for s, a, b in product(_ALL, repeat=3) if a * b < 0 or s == (a or b)
]


def _narrow(s: Signs, a: Signs, b: Signs) -> tuple[Signs, Signs, Signs]:
    cases = [r for r in _VALID if r[0] in s and r[1] in a and r[2] in b]
    return (
        frozenset(x[0] for x in cases),
        frozenset(x[1] for x in cases),
        frozenset(x[2] for x in cases),
    )


_TABLE = {row: _narrow(*row) for row in product(_DOMAINS, repeat=3)}


def _shares(p: Point, cache: dict[Point, Shares]) -> Shares:
    """Use proportional integer weights as a common key for equivalent trees."""
    pending = [p]
    while pending:
        q = pending[-1]
        if q in cache:
            pending.pop()
        elif isinstance(q, int):
            cache[q] = ((q, 1),)
        elif q[0] not in cache or q[1] not in cache:
            pending.extend(q)
        else:
            x, y = cache[q[0]], cache[q[1]]
            if not x or not y or x == y:
                cache[q] = ()
                continue
            sx, sy = sum(v for _, v in x), sum(v for _, v in y)
            weights = {i: v * sy for i, v in x}
            for i, v in y:
                weights[i] = weights.get(i, 0) + v * sx
            factor = gcd(*weights.values())
            cache[q] = tuple((i, weights[i] // factor) for i in sorted(weights))
    return cache[p]


def _eligible(p: Shares, x: Shares, y: Shares) -> bool:
    # With distinct participants, any two cover at least two Entities.
    return bool(
        p and x and y and len({p, x, y}) == 3 and len({i for i, _ in p + x + y}) >= 3
    )


def legal(p: Point, x: Point, y: Point) -> bool:
    """Check distinct contributions and Participation, including nested members."""
    cache: dict[Point, Shares] = {}
    return _eligible(_shares(p, cache), _shares(x, cache), _shares(y, cache))


class Propagation:
    """Keep a finite network of member comparisons across multiple questions."""

    def __init__(self, facts: list[Decision], graph: Relations) -> None:
        """Start with the original decisions and a graph seeded by the caller."""
        self.graph = graph
        self._version = graph.version
        self._shares: dict[Point, Shares] = {}
        self._points: dict[Shares, Point] = {}
        self._domains: dict[Query, Signs] = {}
        self._uses: dict[Query, list[Rule]] = {}
        self._dirty: dict[Rule, None] = {}
        self._fresh: dict[Query, None] = {}
        self._seen: set[Query] = set()
        self._original = set(facts)
        for p, x, y, v in facts:
            key, orientation = self._include(p, x, y)
            self._domains[key] = frozenset((v * orientation,))

    def _include(self, p: Point, x: Point, y: Point) -> tuple[Query, int]:
        """Share answers by contributions while retaining each decomposition."""
        a, b = _shares(x, self._shares), _shares(y, self._shares)
        orientation = 1 if a < b else -1
        if orientation == -1:
            a, b, x, y = b, a, y, x
        x, y = self._points.setdefault(a, x), self._points.setdefault(b, y)

        def register(subject: Point) -> Query | None:
            s = _shares(subject, self._shares)
            if not _eligible(s, a, b):
                return None
            key = self._points.setdefault(s, subject), x, y
            if key not in self._domains:
                self._domains[key] = _ALL
                self._uses[key] = []
                self._fresh[key] = None
            return key

        target = register(p)
        if target is None:
            raise ValueError("Question violates Participation")
        pending = [(p, target)]
        while pending:
            parent, key = pending.pop()
            if isinstance(parent, int) or (parent, x, y) in self._seen:
                continue
            self._seen.add((parent, x, y))
            left, right = parent
            u, v = register(left), register(right)
            if u is None or v is None:
                continue
            rule = key, u, v
            for q in rule:
                self._uses[q].append(rule)
            self._dirty[rule] = None
            pending.extend(((left, u), (right, v)))
        return target, orientation

    def _restrict(self, key: Query, signs: Signs, found: list[Decision]) -> None:
        domain = self._domains[key]
        reduced = domain & signs
        if reduced == domain:
            return
        if not reduced:
            raise ValueError("Inconsistent decisions")
        self._domains[key] = reduced
        for rule in self._uses[key]:
            self._dirty[rule] = None
        p, x, y = key
        if len(reduced) == 1:
            decision = (*key, next(iter(reduced)))
            found.append(decision)
            self.graph.decision(*decision)
        elif 1 not in reduced:
            self.graph.weak(p, x, y)
        else:
            self.graph.weak(p, y, x)

    def infer(self, query: Query, *, repeat: bool = True) -> list[Decision]:
        """Return new forced answers, reporting the target in the order asked."""
        target, orientation = self._include(*query)
        result: list[Decision] = []
        while True:
            check = (
                self._domains.keys()
                if self.graph.version != self._version
                else self._fresh.keys()
            )
            self._version = self.graph.version
            for key in check:
                if len(self._domains[key]) > 1:
                    self._restrict(key, self.graph.comparison(*key), result)
            self._fresh.clear()
            current = self._dirty
            self._dirty = {}
            for rule in current:
                a, b, c = rule
                values = _TABLE[(self._domains[a], self._domains[b], self._domains[c])]
                for key, signs in zip(rule, values, strict=True):
                    self._restrict(key, signs, result)
            if not repeat or (not self._dirty and self._version == self.graph.version):
                break
        if len(self._domains[target]) == 1:
            v = next(iter(self._domains[target]))
            canonical = (*target, v)
            if canonical in result:
                result.remove(canonical)
            answer = (*query, v * orientation)
            if answer not in self._original:
                result.append(answer)
        return result


def propagate(
    facts: list[Decision], query: Query, graph: Relations, *, repeat: bool = True
) -> list[Decision]:
    """Propagate Agreement and its reverse on the decision and query trees."""
    return Propagation(facts, graph).infer(query, repeat=repeat)
