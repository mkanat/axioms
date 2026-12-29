"""Alternate local geometric deductions, graph inference and Agreement.

The record is static. Only forced conclusions are reusable as decisions.
Weak graph edges can feed later deductions but never certify feasibility.
Fallback solves the original question with all its original constraints.
"""

# ruff: file-ignore[private-member-access]  # Share the exact baseline and its deadline.
from __future__ import annotations

from time import perf_counter
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.combinations.triangle import Triangle
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.local import consequences
from ai.inference.experiments.algorithms.propagation.propagate import Propagation, legal
from ai.inference.experiments.algorithms.propagation.relations import Relations
from ai.inference.experiments.algorithms.propagation.substitution import Substitution

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query


class _TimedLinear(Linear):
    """Share the caller's deadline across both preference checks."""

    deadline: float = 0

    @override
    def _possible(self, condition: object) -> bool:
        self._solver.set(timeout=geometry._remaining(self.deadline))
        try:
            return super()._possible(condition)
        except RuntimeError as exc:
            raise TimeoutError("Linear fallback inconclusive") from exc


class Integrated:
    """Use substitutions once, then feed new decisions back between rules."""

    def __init__(  # ruff: ignore[too-many-arguments]  # One switch per ablation.
        self,
        facts: list[Decision],
        *,
        timeout_ms: int = 250,
        repeat: bool = True,
        substitution: bool = True,
        graph: bool = True,
        local: bool = True,
        agreement: bool = True,
        weak: bool = True,
    ) -> None:
        """Defer index construction until the first question, within its budget."""
        self._original = facts
        self._timeout = timeout_ms
        self._repeat = repeat
        self._substitute = substitution
        self._use_graph = graph
        self._local = local
        self._agreement = agreement
        self._weak = weak
        self._graph = Relations(enabled=graph)
        self._aliases: Substitution | None = None
        self._facts: list[Decision] = []
        self._known: dict[Query, int] = {}
        self._ready = False
        self._ordinary = False
        self._rows: list[geometry.Decision] | None = None
        self._linear: _TimedLinear | None = None
        self._network: Propagation | None = None
        self._local_seen = (-1, -1)
        self._balanced = False
        self.rounds = 0
        self.fallback_calls = 0

    def _record(self, facts: list[Decision]) -> None:
        for p, x, y, v in facts:
            if (p, x, y) not in self._known:
                self._known[(p, x, y)] = v
                self._known[(p, y, x)] = -v
                self._facts.append((p, x, y, v))

    def _prepare(self) -> None:
        facts = self._original
        self._ordinary = all(
            isinstance(p, int) and isinstance(x, int) and isinstance(y, int)
            for p, x, y, _ in facts
        )
        if self._substitute and not self._ordinary:
            aliases = Substitution(facts)
            if aliases.changed and aliases.safe:
                self._aliases = aliases
                facts = aliases.facts
        self._record(facts)
        for fact in self._facts:
            self._graph.decision(*fact)
        self._ready = True

    def _lookup(self, q: Query) -> frozenset[int] | None:
        if q in self._known:
            return frozenset({self._known[q]})
        signs = self._graph.comparison(*q)
        if len(signs) == 1 or (
            self._ordinary and self._use_graph and all(isinstance(i, int) for i in q)
        ):
            return signs
        return None

    def _infer(self, q: Query, deadline: float) -> frozenset[int] | None:
        if self._aliases is not None:
            rewrite = self._aliases.rewrite
            q = rewrite(q[0]), rewrite(q[1]), rewrite(q[2])
        if not legal(*q):
            return None
        result = self._lookup(q)
        while result is None:
            geometry._remaining(deadline)
            self.rounds += 1
            before = len(self._facts), self._graph.version
            if self._local and not self._ordinary and self._local_seen != before:
                self._local_seen = before
                extra = consequences(self._facts, self._graph, weak=self._weak)
                if extra:
                    self._record(extra)
                    self._network = None
            if self._agreement:
                if self._network is None:
                    eligible = [r for r in self._facts if legal(r[0], r[1], r[2])]
                    self._network = Propagation(eligible, self._graph)
                self._record(self._network.infer(q, repeat=self._repeat))
            result = self._lookup(q)
            if not self._repeat or before == (len(self._facts), self._graph.version):
                break
        return result

    def _exact(self, q: Query, deadline: float) -> frozenset[int]:
        self.fallback_calls += 1
        if self._rows is None:
            self._rows = [(geometry._row(p, x, y), v) for p, x, y, v in self._original]
            self._balanced = all(not sum(r.values()) for r, _ in self._rows)
        row = geometry._row(*q)
        if self._balanced and not sum(row.values()):
            if self._linear is None:
                self._linear = _TimedLinear(self._original)
            self._linear.deadline = deadline
            return self._linear.answer(*q)
        return Triangle._infer(row, self._rows, deadline)  # pyrefly: ignore[protected-access]  # Pass the original deadline and rows.

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Return the full possible set, charging setup to the first query."""
        deadline = perf_counter() + self._timeout / 1000
        if not self._ready:
            self._prepare()
        q = p, x, y
        result = self._infer(q, deadline)
        if result is None:
            geometry._remaining(deadline)
            result = self._exact(q, deadline)
        geometry._remaining(deadline)
        return result
