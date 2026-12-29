"""Propagate weak and strict comparisons of distances on a consistent record.

Each vertex names a distance between distinct individuals. A weak path permits
a tie. A single strict edge anywhere along a path rules it out. On mixed
records, a missing path never certifies the existence of a drawing.
"""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.matching import _leaves  # ruff: ignore[import-private-name]  # Same integer midpoint expansion as Matching.

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Point

type Pair = tuple[int, int]
type Comparison = tuple[Pair, Pair, int] | int | None

_FIRST = frozenset({-1})
_TIE = frozenset({0})
_SECOND = frozenset({1})
_WEAK = _FIRST | _TIE
_REVERSE = _SECOND | _TIE
_ALL = _WEAK | _SECOND


def _pair(a: int, b: int) -> Pair:
    return (a, b) if a <= b else (b, a)


def _coefficients(p: Point, x: Point, y: Point) -> dict[int, list[int]]:
    leaves = [_leaves(v) for v in (p, x, y)]
    depth = max(h for group in leaves for _, h in group)
    # Map each Entity to its coefficient in each of the two displacements.
    coeff: dict[int, list[int]] = {}
    for group, (u, v) in zip(leaves, ((1, 1), (-1, 0), (0, -1)), strict=True):
        for i, h in group:
            weight = 1 << (depth - h)
            row = coeff.setdefault(i, [0, 0])
            row[0] += u * weight
            row[1] += v * weight
    return coeff


def _comparison(p: Point, x: Point, y: Point) -> Comparison:
    """Return (L, R, sign(a-b)) for a*L² vs b*R², a fixed sign, or unknown."""
    if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
        if len({p, x, y}) < 3:
            return int(x != p) - int(y != p)
        return (p, x), (p, y), 0
    coeff = _coefficients(p, x, y)
    # Same squared-distance expansion as Matching, allowing unequal weights.
    positive: list[tuple[Pair, int]] = []
    negative: list[tuple[Pair, int]] = []
    active = [i for i, (u, v) in coeff.items() if u or v]
    for i, j in combinations(active, 2):
        a, b = coeff[i]
        c, d = coeff[j]
        value = b * d - a * c
        if value > 0:
            positive.append(((i, j), value))
        elif value < 0:
            negative.append(((i, j), -value))
        if positive and negative and len(positive) + len(negative) > 2:
            return None
    if not positive or not negative:
        return int(bool(positive)) - int(bool(negative))
    (left, m), (right, n) = positive[0], negative[0]
    return left, right, int(m > n) - int(m < n)


class Relations:
    """A growing graph of necessary distance orders with cached source searches."""

    def __init__(self, *, enabled: bool = True) -> None:
        """Start with no nontrivial inequalities."""
        self.enabled = enabled
        self.version = 0
        self._edges: dict[Pair, dict[Pair, bool]] = {}
        self._targets: set[Pair] = set()
        self._cache: dict[Pair, dict[Pair, bool]] = {}

    def _path(self, start: Pair, end: Pair) -> bool | None:
        """Return True for a strict path, False for weak only, None for none."""
        if start not in self._edges or end not in self._targets:
            return None
        if start not in self._cache:
            seen = {start: False}
            pending = [start]
            while pending:
                node = pending.pop()
                strict = seen[node]
                for other, edge in self._edges.get(node, {}).items():
                    new = strict or edge
                    if other not in seen or (new and not seen[other]):
                        # A later strict path upgrades every reachable successor.
                        seen[other] = new
                        pending.append(other)
            self._cache[start] = seen
        return self._cache[start].get(end)

    def add(self, left: Pair, right: Pair, *, strict: bool) -> bool:
        """Insert left <= right or left < right. Report a stronger bound."""
        if not self.enabled:
            return False
        a, b = _pair(*left), _pair(*right)
        if a == b:
            return False
        current = self._path(a, b)
        if current is not None and (current or not strict):
            return False
        self._edges.setdefault(a, {})[b] = strict
        self._targets.add(b)
        self._cache.clear()
        self.version += 1
        return True

    def allowed(self, left: Pair, right: Pair) -> frozenset[int]:
        """Bound sign(left-right) by all consequences of the graph."""
        if not self.enabled:
            return _ALL
        a, b = _pair(*left), _pair(*right)
        if a == b:
            return _TIE
        forward = self._path(a, b)
        if forward:
            return _FIRST
        backward = self._path(b, a)
        if backward:
            return _SECOND
        if forward is not None:
            return _TIE if backward is not None else _WEAK
        return _REVERSE if backward is not None else _ALL

    def weak(self, p: Point, x: Point, y: Point) -> bool:
        """Record that p is at least as close to x as to y, if reducible."""
        if not self.enabled:
            return False
        result = _comparison(p, x, y)
        if not isinstance(result, tuple):
            return False
        left, right, scale = result
        return scale >= 0 and self.add(left, right, strict=scale > 0)

    def decision(self, p: Point, x: Point, y: Point, sign: int) -> bool:
        """Extract pair orders, even when L and R have no Entity in common."""
        if not self.enabled:
            return False
        result = _comparison(p, x, y)
        if not isinstance(result, tuple):
            return False
        left, right, scale = result
        # For positive L and R, a*L² <= b*R² with a>b forces L < R.
        changed = False
        if sign <= 0 and scale >= 0:
            changed = self.add(left, right, strict=sign < 0 or scale > 0)
        if sign >= 0 and scale <= 0:
            changed = self.add(right, left, strict=sign > 0 or scale < 0) or changed
        return changed

    def comparison(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Return a superset of the answers, retaining all unproved options."""
        if not self.enabled:
            return _ALL
        result = _comparison(p, x, y)
        if result is None:
            return _ALL
        if isinstance(result, int):
            return frozenset({result})
        left, right, scale = result
        signs = self.allowed(left, right)
        if not scale:
            return signs
        if scale < 0:
            return _FIRST if 1 not in signs else _ALL
        return _SECOND if -1 not in signs else _ALL
