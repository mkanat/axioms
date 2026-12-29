"""Two exact inference algorithms for consistent records with arbitrary Collections.

Both use the Python bindings from the pinned z3-solver wheel. Each answer has
one wall-clock budget for setup and all solver calls combined. A timeout or
unknown result raises TimeoutError and never counts as an impossible answer.
"""

from __future__ import annotations

from fractions import Fraction
from importlib import import_module
from itertools import combinations
from math import gcd, lcm
from time import perf_counter

z3 = import_module("z3")

type Participant = int | tuple[Participant, Participant]
type Fact = tuple[Participant, Participant, Participant, int]
type Pair = tuple[int, int]
type Row = dict[Pair, int]
type Decision = tuple[Row, int]
type Point = tuple[str, ...]

_SIGNS = {-1: "<", 0: "=", 1: ">"}


def _remaining(deadline: float) -> int:
    milliseconds = int((deadline - perf_counter()) * 1000)
    if milliseconds < 1:
        raise TimeoutError("Answer budget exhausted")
    return milliseconds


def _possible(
    drawing: str, target: str, sign: int, deadline: float, *, linear: bool = False
) -> bool:
    """Use an independent, nonincremental solver for each candidate."""
    _remaining(deadline)
    solver = z3.SolverFor("QF_LRA" if linear else "QF_NRA")
    solver.from_string(f"{drawing}(assert ({_SIGNS[sign]} {target} 0))")
    solver.set(timeout=_remaining(deadline))
    result = solver.check()
    _remaining(deadline)
    if result == z3.unknown:
        raise TimeoutError(solver.reason_unknown())
    return bool(result == z3.sat)


def _entities(p: Participant) -> set[int]:
    if isinstance(p, int):
        return {p}
    return _entities(p[0]) | _entities(p[1])


def _squared(a: Point, b: Point) -> str:
    terms = [f"(^ (- {x} {y}) 2)" for x, y in zip(a, b, strict=True) if x != y]
    return f"(+ {' '.join(terms)})" if terms else "0"


def _coordinates(ids: list[int]) -> tuple[str, dict[int, Point]]:
    """Translate, rotate and rescale without losing degenerate drawings."""
    variables: list[str] = []
    points: dict[int, Point] = {}
    for i, entity in enumerate(ids):
        # The ith point needs at most i coordinates after fixing the origin.
        active = [f"x{i}_{j}" for j in range(i)] if i != 1 else ["1.0"]
        if i > 1:
            variables.extend(f"(declare-const {x} Real)" for x in active)
        points[entity] = tuple(active + ["0.0"] * (len(ids) - i - 1))
    for a, b in combinations(points.values(), 2):
        variables.append(f"(assert (> {_squared(a, b)} 0))")
    return "".join(variables), points


def _position(p: Participant, points: dict[int, Point]) -> Point:
    if isinstance(p, int):
        return points[p]
    left, right = (_position(member, points) for member in p)
    return tuple(
        x if x == y else f"(/ (+ {x} {y}) 2.0)"
        for x, y in zip(left, right, strict=True)
    )


class Euclidean:
    """Use the Euclidean algorithm in ai/algorithms.md and try all three answers."""

    def __init__(self, facts: list[Fact], *, timeout_ms: int = 1000) -> None:
        """Store the consistent record and per-answer time budget."""
        self.facts = facts
        self.timeout_ms = timeout_ms

    def answer(
        self, subject: Participant, first: Participant, second: Participant
    ) -> frozenset[int]:
        """Return all signs of the difference of the two squared distances."""
        deadline = perf_counter() + self.timeout_ms / 1000
        ids = _entities(subject) | _entities(first) | _entities(second)
        for p, a, b, _ in self.facts:
            ids.update(_entities(p), _entities(a), _entities(b))
        drawing, points = _coordinates(sorted(ids))

        def comparison(p: Participant, a: Participant, b: Participant) -> str:
            origin = _position(p, points)
            left = _squared(origin, _position(a, points))
            right = _squared(origin, _position(b, points))
            return f"(- {left} {right})"

        drawing += "".join(
            f"(assert ({_SIGNS[sign]} {comparison(p, a, b)} 0))"
            for p, a, b, sign in self.facts
        )
        target = comparison(subject, first, second)
        return frozenset(
            sign for sign in _SIGNS if _possible(drawing, target, sign, deadline)
        )


def _shares(p: Participant) -> dict[int, Fraction]:
    if isinstance(p, int):
        return {p: Fraction(1)}
    a, b = (_shares(member) for member in p)
    zero = Fraction(0)
    return {i: (a.get(i, zero) + b.get(i, zero)) / 2 for i in a.keys() | b.keys()}


def _row(subject: Participant, first: Participant, second: Participant) -> Row:
    """Expand squared distances, clearing common terms and positive scale."""
    p, a, b = (_shares(point) for point in (subject, first, second))
    ids = sorted(p.keys() | a.keys() | b.keys())
    left = [p.get(i, 0) - a.get(i, 0) for i in ids]
    right = [p.get(i, 0) - b.get(i, 0) for i in ids]
    # ||sum u_i x_i||^2 = -sum_{i<j} u_i u_j ||x_i-x_j||^2 when sum u_i = 0.
    terms = {
        (ids[i], ids[j]): c
        for i, j in combinations(range(len(ids)), 2)
        if (c := right[i] * right[j] - left[i] * left[j])
    }
    scale = lcm(*(x.denominator for x in terms.values()))
    integers = {pair: int(c * scale) for pair, c in terms.items()}
    divisor = gcd(*integers.values())
    return {pair: c // divisor for pair, c in integers.items()}


def _connected(target: Row, facts: list[Decision]) -> tuple[list[int], list[Decision]]:
    """Discard components that can be drawn separately and translated away."""
    ids = {i for pair in target for i in pair}
    kept: list[Decision] = []
    pending = facts
    while pending:
        rest: list[Decision] = []
        for fact in pending:
            members = {i for pair in fact[0] for i in pair}
            if ids.isdisjoint(members):
                rest.append(fact)
            else:
                ids.update(members)
                kept.append(fact)
        if len(rest) == len(pending):
            break
        pending = rest
    return sorted(ids), kept


# With four Entities the six squared distances in combination order are
# AB, AC, AD, BC, BD, CD. Twice the Gram matrix of the vectors from A is
# [[x,u,v],[u,y,w],[v,w,z]]. Check all principal minors, allowing zeros.
_TETRAHEDRON = """
(assert (= d0 1))
(define-fun x () Real (* 2 d0))
(define-fun y () Real (* 2 d1))
(define-fun z () Real (* 2 d2))
(define-fun u () Real (- (+ d0 d1) d3))
(define-fun v () Real (- (+ d0 d2) d4))
(define-fun w () Real (- (+ d1 d2) d5))
(assert (>= (* x y) (* u u)))
(assert (>= (* x z) (* v v)))
(assert (>= (* y z) (* w w)))
(assert (>= (+ (* x y z) (* 2 u v w)) (+ (* x w w) (* y v v) (* z u u))))
"""


def _system(
    ids: list[int], facts: list[Decision], target: Row
) -> tuple[str, str, bool]:
    """Select an exact description of the remaining comparisons."""
    balanced = sum(target.values()) == 0 and all(
        sum(row.values()) == 0 for row, _ in facts
    )
    pairs = list(combinations(ids, 2))
    if balanced or len(ids) <= 4:
        distances = {pair: f"d{i}" for i, pair in enumerate(pairs)}
        drawing = "".join(
            f"(declare-const {d} Real)(assert (> {d} 0))" for d in distances.values()
        )
        # For balanced rows, adding a large constant to all squared distances
        # preserves every sign and yields a Euclidean drawing near a simplex.
        if not balanced and len(ids) == 3:
            # Heron's inequality includes collinear configurations.
            x, y, z = distances.values()
            drawing += (
                f"(assert (= {x} 1))"
                f"(assert (>= (* 4 {x} {y}) (^ (- (+ {x} {y}) {z}) 2)))"
            )
        elif not balanced and len(ids) == 4:
            drawing += _TETRAHEDRON
    else:
        drawing, points = _coordinates(ids)
        distances = {(i, j): _squared(points[i], points[j]) for i, j in pairs}

    def expand(row: Row) -> str:
        terms = [
            f"(* {c if c > 0 else f'(- {-c})'} {distances[pair]})"
            for pair, c in row.items()
        ]
        return f"(+ {' '.join(terms)})"

    drawing += "".join(
        f"(assert ({_SIGNS[sign]} {expand(row)} 0))" for row, sign in facts
    )
    return drawing, expand(target), balanced


class Hybrid:
    """Use cancellation, independence and the rules of Part IV before geometry."""

    def __init__(self, facts: list[Fact], *, timeout_ms: int = 1000) -> None:
        """Store the consistent record and per-answer time budget."""
        self.facts = facts
        self.timeout_ms = timeout_ms

    def answer(
        self, subject: Participant, first: Participant, second: Participant
    ) -> frozenset[int]:
        """Compute all allowed answers under the same budget as Euclidean."""
        deadline = perf_counter() + self.timeout_ms / 1000
        target = _row(subject, first, second)
        facts = [(_row(p, a, b), sign) for p, a, b, sign in self.facts]
        result = self._infer(target, facts, deadline)
        _remaining(deadline)
        return result

    @staticmethod
    def _infer(target: Row, facts: list[Decision], deadline: float) -> frozenset[int]:
        if not target:
            return frozenset({0})
        reverse = {pair: -c for pair, c in target.items()}
        ids, kept = _connected(target, facts)
        for row, sign in kept:
            if row == target:
                return frozenset({sign})
            if row == reverse:
                return frozenset({-sign})

        drawing, query, linear = _system(ids, kept, target)
        if not _possible(drawing, query, 0, deadline, linear=linear):
            # Opposite preferences would allow a tie by interpolation.
            first = _possible(drawing, query, -1, deadline, linear=linear)
            return frozenset({-1 if first else 1})

        # With a tie available, mix that drawing with any drawing satisfying
        # just the equalities. A sufficiently small positive weight on the
        # second preserves every given strict preference and yields its answer.
        equalities = [fact for fact in kept if fact[1] == 0]
        if len(equalities) < len(kept):
            ids, equalities = _connected(target, equalities)
            drawing, query, linear = _system(ids, equalities, target)
        if linear:
            # In a balanced system, perturbing a regular simplex in either
            # direction preserves all the equalities.
            free = not equalities or _possible(
                drawing, query, -1, deadline, linear=True
            )
            return frozenset(_SIGNS) if free else frozenset({0})
        return frozenset(
            sign
            for sign in _SIGNS
            if sign == 0 or _possible(drawing, query, sign, deadline)
        )
