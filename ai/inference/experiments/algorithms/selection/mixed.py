"""Choose an exact algorithm for a record containing Collection comparisons.

Only the number of upcoming questions is known at setup. All indexes are lazy,
charging construction to the first query that uses each one. A partial answer
from the optional rule pass cannot replace a complete result.
"""
# ruff: file-ignore[private-member-access]  # Reuse graph and solver primitives under one deadline.

from __future__ import annotations

from collections import Counter
from contextlib import suppress
from math import gcd
from time import perf_counter
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import geometry, matching
from ai.inference.experiments.algorithms.combinations import agreement
from ai.inference.experiments.algorithms.combinations.triangle import Triangle
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.propagation import (
    crossover,
    disjoint,
    integrated,
)
from ai.inference.experiments.algorithms.propagation.cycles import Signed
from ai.inference.experiments.algorithms.propagation.general_agreement import Indexed
from ai.inference.experiments.algorithms.propagation.reroute import Restart

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query

_TIE = frozenset({0})


def _row(p: Point, x: Point, y: Point) -> geometry.Row:
    """Reduce a comparison to primitive signed coefficients with ordered pair keys."""
    if (
        isinstance(p, int)
        and isinstance(x, int)
        and isinstance(y, int)
        and len({p, x, y}) == 3
    ):
        return {disjoint._pair(p, x): 1, disjoint._pair(p, y): -1}
    try:
        left, right = matching.expand(p, x, y)
    except ValueError:
        return geometry._row(p, x, y)
    factor = gcd(*left.values(), *right.values())
    row = {k: v // factor for k, v in left.items()}
    row.update((k, -v // factor) for k, v in right.items())
    return row


class Mixed:
    """Dispatch by the structure of the actual decisions and current question."""

    def __init__(
        self,
        facts: list[Decision],
        count: int,
        *,
        timeout_ms: int = 250,
        rules: bool = False,
        adaptive: bool = False,
    ) -> None:
        """Keep the full record for fallbacks and never inspect future questions."""
        self.facts = facts
        self._count = count
        self._timeout = timeout_ms / 1000
        self._rules = integrated.Integrated(facts) if rules else None
        self._adaptive = adaptive and not rules
        self._repeat = False
        self._seeded: agreement.Agreement | None = None
        self._indexed: Indexed | None = None
        self._signed: Signed | None = None
        self._tried_signed = False
        self._rows: list[geometry.Decision] = []
        self._ready = False
        self._known: dict[frozenset[tuple[geometry.Pair, int]], int] = {}
        self._orders = False
        self._balanced = False
        self._graph: Ideals | matching.Matching | None = None
        self._linear: integrated._TimedLinear | None = None
        self.route = ""

    def _prepare(self) -> None:
        rows = [(_row(p, x, y), v) for p, x, y, v in self.facts]
        self._rows = [(row, v) for row, v in rows if row]
        self._balanced = all(sum(row.values()) == 0 for row, _ in self._rows)
        self._orders = self._balanced and all(len(row) == 2 for row, _ in self._rows)
        if self._count > 1:
            self._known = {frozenset(row.items()): v for row, v in self._rows}

        if self._adaptive and self._balanced and self._count > 1 and not self._orders:
            pairs = Counter(frozenset((x, y)) for _, x, y, _ in self.facts)
            self._repeat = max(pairs.values(), default=0) >= 4
        if self._adaptive and not self._balanced:
            ties = sum(
                v == 0 and any(isinstance(i, tuple) for i in (p, x, y))
                for p, x, y, v in self.facts
            )
            if ties >= 2:
                self._rules = integrated.Integrated(self.facts)

    def _agree(self, p: Point, x: Point, y: Point) -> int | None:
        """Use only the proof step, keeping linear fallback under our own deadline."""
        if isinstance(x, int) and isinstance(y, int):
            if not agreement._eligible(p, x, y):
                return None
            if self._seeded is None:
                self._seeded = crossover.seeded(self.facts)
            sign = self._seeded._lookup(p, min(x, y), max(x, y), set())  # pyrefly: ignore[protected-access]
            return -sign if sign is not None and x > y else sign
        if self._indexed is None:
            self._indexed = Indexed(self.facts)
        return self._indexed._agreement.sign(*self._indexed._encode(p, x, y))  # pyrefly: ignore[protected-access]

    def _graph_answer(self, q: Query) -> frozenset[int]:
        if self._graph is None:
            edges: list[disjoint.Edge] = []
            for row, v in self._rows:
                (a, sign), (b, _) = row.items()
                edges.append((a, b, v * sign))
            if self._count > 1 and len(edges) < 10000:
                self._graph = Ideals(disjoint._Closure(edges))
            else:
                self._graph = matching.Matching(disjoint._Search(edges))
        self.route = "Disjoint"
        return self._graph.answer(*q)

    def _exact(self, q: Query, target: geometry.Row, deadline: float) -> frozenset[int]:
        if self._balanced and not sum(target.values()):
            self.route = "Linear"
            if self._linear is None:
                self._linear = integrated._TimedLinear(self.facts)
            self._linear.deadline = deadline
            return self._linear.answer(*q)
        ids, kept = geometry._connected(target, self._rows)
        geometry._remaining(deadline)
        if len(ids) == 3:
            self.route = "Triangle"
            return Triangle._infer(target, kept, deadline)  # pyrefly: ignore[protected-access]
        if len(ids) <= 4:
            self.route = "Hybrid"
            return geometry.Hybrid._infer(target, kept, deadline)  # pyrefly: ignore[protected-access]
        if not sum(target.values()) and all(not sum(row.values()) for row, _ in kept):
            self.route = "Linear"
            return geometry.Hybrid._infer(target, kept, deadline)  # pyrefly: ignore[protected-access]
        # Hybrid writes O(n^3) coordinate terms before Z3's timeout takes effect.
        # Never materialize billions of terms on a corpus-sized component.
        if len(ids) > 128:
            raise TimeoutError("Component too large for coordinate expansion")
        self.route = "Restart"
        return Restart._infer(target, kept, deadline)  # pyrefly: ignore[protected-access]

    def _recorded(self, target: geometry.Row) -> int | None:
        reverse = {k: -v for k, v in target.items()}
        if self._known:
            if (v := self._known.get(frozenset(target.items()))) is not None:
                return v
            if (v := self._known.get(frozenset(reverse.items()))) is not None:
                return -v
        else:
            for row, v in self._rows:
                if row in (target, reverse):
                    return v if row == target else -v
        return None

    def _choose(self, q: Query, deadline: float) -> frozenset[int]:
        if not self._tried_signed:
            self._tried_signed = True
            with suppress(ValueError):
                self._signed = Signed(self.facts)
        if self._signed is not None:
            with suppress(ValueError):
                self.route = "Signed"
                return self._signed.answer(*q)
        target = _row(*q)
        if not target:
            self.route = "Identity"
            return _TIE
        if not self._ready:
            self._prepare()
            self._ready = True
        geometry._remaining(deadline)
        if self._orders and not sum(target.values()):
            return self._graph_answer(q)
        if (value := self._recorded(target)) is not None:
            self.route = "Recorded"
            return frozenset({value})
        return self._finish(q, target, deadline)

    def _finish(
        self, q: Query, target: geometry.Row, deadline: float
    ) -> frozenset[int]:
        if self._repeat and isinstance(q[0], tuple) and not sum(target.values()):
            sign = self._agree(*q)
            if sign is not None:
                self.route = "Agreement"
                return frozenset({sign})
        if self._rules is not None:
            if not self._rules._ready:  # pyrefly: ignore[protected-access]
                self._rules._prepare()  # pyrefly: ignore[protected-access]
            result = self._rules._infer(q, deadline)  # pyrefly: ignore[protected-access]
            if result is not None and len(result) == 1:
                self.route = "Rules"
                return result
        return self._exact(q, target, deadline)

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Charge every branch and fallback to the same per-question deadline."""
        deadline = perf_counter() + self._timeout
        self.route = ""
        result = self._choose((p, x, y), deadline)
        geometry._remaining(deadline)
        return result
