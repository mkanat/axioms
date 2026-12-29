"""Choose a distance index and a complete graph test on individual decisions."""
# ruff: file-ignore[literal-membership]  # At most three labels on each hot lookup.

from __future__ import annotations

from math import isqrt
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.combinations.word_pairs import Pairs
from ai.inference.experiments.algorithms.ideals import Ideals

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Row
    from ai.inference.experiments.algorithms.chains import Pair


def _closure(rows: list[Row], count: int) -> bool:
    """Amortize an index over fewer questions if the record looks dense.

    These cutoffs are heuristics based on the earlier graph experiments.
    Stop counting labels once even the smallest possible universe is sparse.
    """
    if count < 6:
        return False
    if count >= max(512, len(rows) // 6):
        return True
    limit = (1 + isqrt(1 + 32 * len(rows))) // 2
    labels: set[int] = set()
    for p, a, b, _ in rows:
        labels.add(p)
        labels.add(a)
        labels.add(b)
        if len(labels) > limit:
            return False
    return True


def _cancel(p: Pair, q: Pair) -> Pair | None:
    """Identify the distance left after removing a shared member."""
    a, b = p
    c, d = q
    if a == c:
        return (b, d) if b != d else None
    if a == d:
        return (b, c) if b != c else None
    if b == c:
        return a, d
    if b == d:
        return a, c
    return None


class Graph:
    """Share one graph across all the questions, without previewing them."""

    def __init__(self, facts: list[Decision], count: int, index: str = "auto") -> None:
        """Use only after checking the record contains individual decisions."""
        if index not in {"auto", "search", "closure"}:
            raise ValueError(f"Unknown graph index: {index}")
        rows = cast("list[Row]", facts)
        self.closure = index == "closure" or (index == "auto" and _closure(rows, count))
        self.pairs = Pairs(rows, cross=True, closure=self.closure)
        self.graph = self.pairs.search
        self.general = Ideals(self.graph) if self.closure else self.pairs.fallback

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int] | None:  # ruff: ignore[too-many-return-statements]  # Separate exact methods.
        """Return the complete set, or defer an unbalanced question."""
        if isinstance(x, int) and isinstance(y, int):
            if x == y:
                return frozenset({0})
            if isinstance(p, int):
                if p in (x, y):
                    return None
                return self.graph.answer(p, x, y)
            a, b = p
            if (
                isinstance(a, int)
                and isinstance(b, int)
                and a not in (b, x, y)
                and b not in (x, y)
            ):
                return self.pairs.answer(p, x, y)
        elif (
            isinstance(p, tuple)
            and isinstance(x, tuple)
            and isinstance(y, tuple)
            and all(isinstance(v, int) for v in (*p, *x, *y))
        ):
            left = _cancel(cast("Pair", p), cast("Pair", x))
            right = _cancel(cast("Pair", p), cast("Pair", y))
            if left and right:
                forward = self.graph.reachable(left, right)
                reverse = self.graph.reachable(right, left)
                if forward:
                    return frozenset({0 if reverse else -1})
                return frozenset({1}) if reverse else frozenset({-1, 0, 1})
        try:
            return self.general.answer(p, x, y)
        except ValueError as exc:
            if "unbalanced" not in str(exc):
                raise
            return None
