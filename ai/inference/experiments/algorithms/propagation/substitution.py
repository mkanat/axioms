"""Substitute known midpoint positions inside every participant, then try Agreement.

A successful substitution preserves old drawings. A drawing satisfying the reduced
record can place another Entity on the removed midpoint, violating distinctness in
the original problem. Use the rewritten record only for forced deductions.
"""

# ruff: file-ignore[private-member-access]  # Reuse Marks and Agreement internally.
from __future__ import annotations

from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations import agreement, marks
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.propagation.propagate import legal

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite


def _size(p: Point) -> int:
    return 1 if isinstance(p, int) else _size(p[0]) + _size(p[1])


def _same(p: Point, q: Point) -> bool:
    if isinstance(p, int) or isinstance(q, int):
        return p == q
    return geometry._shares(p) == geometry._shares(q)


def _candidates(facts: list[Decision]) -> set[tuple[int, Point]]:
    candidates: set[tuple[int, Point]] = set()
    for p, x, y, sign in facts:
        if sign:
            continue
        participants = p, x, y
        for b in participants:
            if isinstance(b, int):
                candidates.update((b, m) for m in participants if isinstance(m, tuple))
    return candidates


class Substitution:
    """Find Entity and Collection coincidences among participants of given ties."""

    def __init__(
        self, facts: list[Decision], *, index: marks.Marks | None = None
    ) -> None:
        """Prove coincidence by reducing the squared distance using all equalities."""
        self._aliases: dict[int, Point] = {}
        self.safe = True
        self.facts: list[Decision] = []
        candidates = _candidates(facts)
        if candidates:
            basis = (index or marks.Marks(facts)).basis
            for b, m in sorted(
                candidates, key=lambda pair: (_size(pair[1]), pair[0], repr(pair[1]))
            ):
                if b in self._aliases or b in geometry._entities(m):
                    continue
                if not marks._reduce(geometry._row(b, m, b), basis):
                    self._include(b, m)
        self.changed = bool(self._aliases)
        if not self.changed:
            self.facts = facts.copy()
            return
        for p, x, y, v in facts:
            q = self.rewrite(p), self.rewrite(x), self.rewrite(y)
            if v == 0 and not geometry._row(*q):
                continue
            if self.valid(*q):
                self.facts.append((*q, v))
            else:
                self.safe = False

    def _include(self, b: int, m: Point) -> None:
        """Avoid cycles and exponential growth in chains of midpoint equations."""
        expanded = self.rewrite(m)
        if b in geometry._entities(expanded) or _size(expanded) > 128:
            return
        self._aliases[b] = expanded
        updated = {i: self.rewrite(p) for i, p in self._aliases.items()}
        if any(_size(p) > 128 for p in updated.values()):
            del self._aliases[b]
        else:
            self._aliases = updated

    def rewrite(self, p: Point) -> Point:
        """Expand known positions even inside a nested participant."""
        if isinstance(p, int):
            return self._aliases.get(p, p)
        a, b = self.rewrite(p[0]), self.rewrite(p[1])
        return a if _same(a, b) else (a, b)

    @staticmethod
    def valid(p: Point, x: Point, y: Point) -> bool:
        """Require distinct participants with distinct Entity representatives."""
        return legal(p, x, y)


class _Agreement(agreement.Agreement):
    def lookup(self, p: Point, x: int, y: int) -> int | None:
        """Return only local proofs. The rewritten record can be unbalanced."""
        return self._lookup(p, x, y, set())


class Street:
    """Compare Marks alone with Marks followed by substitution and local Agreement."""

    def __init__(self, facts: list[Decision], *, substitute: bool) -> None:
        """Charge preprocessing and fallback against the same single-question budget."""
        self.deadline = perf_counter() + BUDGET_MS / 1000
        self.original = marks.Marks(facts)
        self.sub = Substitution(facts, index=self.original) if substitute else None
        self.hit = False

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Try a local derivation before consulting the original record."""
        sub = self.sub
        if sub and sub.changed and sub.safe:
            target, first, second = sub.rewrite(p), sub.rewrite(x), sub.rewrite(y)
            if (
                isinstance(first, int)
                and isinstance(second, int)
                and sub.valid(target, first, second)
                and agreement._eligible(target, first, second)
            ):
                a, b = sorted((first, second))
                v = _Agreement(sub.facts).lookup(target, a, b)
                if v is not None:
                    self.hit = True
                    geometry._remaining(self.deadline)
                    return frozenset({v if a == first else -v})
        self.original.timeout_ms = geometry._remaining(self.deadline)
        return self.original.answer(p, x, y)


def street(seed: int, mode: str) -> Case:
    """Ask about C after a midpoint tie and one endpoint preference.

    Main Street has B halfway between A and C. Either a tie between M=(A,C)
    and (B,M) at B, or AB=AM and BA=BC, establishes B=M. For the nested
    version F=(B,C) replaces B as judge and B replaces A as known endpoint.
    A consistent drawing puts the tied judge at zero, the endpoints at ±1
    and the alternatives at ±4. For both control questions an arbitrary
    subject can favor either alternative or tie, by moving along a line.
    """
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    a, b, c, d, e, f = rng.sample(range(6), 6)
    m = (a, c) if rng.randrange(2) else (c, a)
    facts: list[Decision] = [(b, m, (b, m), 0)]
    sign = rng.choice((-1, 1))
    target: Query = (c, d, e)
    expected = frozenset({-sign})
    if mode == "miss":
        facts = [(a, b, m, 0)]
        target = (d, b, m)
        expected = frozenset({-1, 0, 1})
    elif mode == "open":
        target = (d, b, a)
        expected = frozenset({-1, 0, 1})
    elif mode == "nested":
        facts.extend([(f, (b, c), (f, (b, c)), 0), (f, d, e, 0), (b, d, e, sign)])
    else:
        if mode == "two":
            facts = [(a, b, m, 0), (b, a, c, 0)]
        facts.extend([(b, d, e, 0), (a, d, e, sign)])
    rng.shuffle(facts)
    return Case(facts, [target], [expected], complete=True)


def suites() -> dict[str, Suite]:
    """Use a 250 ms deadline for each of five single-query problems."""

    def suite(mode: str) -> Suite:
        return (
            lambda seed: street(seed, mode),
            {
                "Marks": lambda c: Street(c.facts, substitute=False),
                "Substitute": lambda c: Street(c.facts, substitute=True),
            },
        )

    return {mode: suite(mode) for mode in ("street", "two", "nested", "miss", "open")}


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31001)
