"""Select an exact inference method from the decisions and arriving questions."""

from __future__ import annotations

from math import isqrt
from typing import TYPE_CHECKING, ClassVar

from ai.inference.experiments.algorithms.selection.graph import Graph
from ai.inference.experiments.algorithms.selection.mixed import Mixed

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Case, Decision, Point


def _dense(facts: list[Decision]) -> bool:
    """At least one comparison per possible unordered pair, on average."""
    cap = (1 + isqrt(1 + 8 * len(facts))) // 2
    labels: set[Point] = set()
    for p, a, b, _ in facts:
        labels.add(p)
        labels.add(a)
        labels.add(b)
        if len(labels) > cap:
            return False
    return bool(labels)


def _nested(p: Point) -> bool:
    return isinstance(p, tuple) and (isinstance(p[0], tuple) or isinstance(p[1], tuple))


class Selector:
    """Share work across a batch without reading any future question."""

    mixed_solver: ClassVar[type[Mixed]] = Mixed

    def __init__(  # ruff: ignore[too-many-arguments]  # Independent experimental switches.
        self,
        facts: list[Decision],
        count: int,
        *,
        index: str = "auto",
        rules: bool = False,
        adaptive: bool = False,
        timeout_ms: int = 250,
    ) -> None:
        """Inspect only the record. The count is a performance hint."""
        self._facts = facts
        self._count = count
        self._timeout = timeout_ms
        self._rules = rules
        self._adaptive = adaptive
        self._mixed: Mixed | None = None
        self._graph: Graph | None = None
        self._individual = all(
            isinstance(p, int) and isinstance(a, int) and isinstance(b, int)
            for p, a, b, _ in facts
        )
        self._defer = self._individual and adaptive and index == "auto"
        if self._individual and not self._defer:
            self._graph = Graph(facts, count, index)

    @property
    def graph_index(self) -> str | None:
        """Report the active index for individual decisions, if any."""
        if self._graph is None:
            return None
        return "closure" if self._graph.closure else "search"

    def _start(self, p: Point, x: Point, y: Point) -> Graph:
        # A single wide question can require many more paths than a small batch.
        wide = _nested(p) or _nested(x) or _nested(y)
        many = self._count >= max(512, len(self._facts) // 6)
        closure = many or ((wide or self._count >= 6) and _dense(self._facts))
        return Graph(self._facts, self._count, "closure" if closure else "search")

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Retain all decisions when a query needs more than the graph."""
        if self._defer:
            self._graph = self._start(p, x, y)
            self._defer = False
        if self._graph is not None:
            result = self._graph.answer(p, x, y)
            if result is not None:
                return result
        if self._mixed is None:
            self._mixed = self.mixed_solver(
                self._facts,
                self._count,
                timeout_ms=self._timeout,
                rules=self._rules,
                adaptive=self._adaptive,
            )
        return self._mixed.answer(p, x, y)


def select(
    case: Case,
    *,
    index: str = "auto",
    rules: bool = False,
    adaptive: bool = False,
    timeout_ms: int = 250,
) -> Selector:
    """Benchmark adapter. Neither the questions nor their answers guide selection."""
    return Selector(
        case.facts,
        len(case.questions),
        index=index,
        rules=rules,
        adaptive=adaptive,
        timeout_ms=timeout_ms,
    )
