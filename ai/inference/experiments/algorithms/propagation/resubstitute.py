"""Compare one extra substitution pass with broader initial candidate generation."""

# ruff: file-ignore[private-member-access]  # Reuse exact squared-distance row reduction.
from __future__ import annotations

from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations import marks
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.propagation.feedback import Timed
from ai.inference.experiments.algorithms.propagation.integrated import Integrated
from ai.inference.experiments.algorithms.propagation.substitution import Substitution

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup, Suite
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query


class Revisit(Integrated):
    """On a miss with new ties, try substitution and propagation once more."""

    _initial: int = 0

    @override
    def _prepare(self) -> None:
        super()._prepare()
        self._initial = len(self._facts)

    def _second(self, q: Query, deadline: float) -> frozenset[int] | None:
        self._prepare()
        if self._aliases is None:
            return None
        return super()._infer(q, deadline)

    @override
    def _infer(self, q: Query, deadline: float) -> frozenset[int] | None:
        result = super()._infer(q, deadline)
        if result:
            return result
        ties = [row for row in self._facts[self._initial :] if row[3] == 0]
        if not ties:
            return result
        if self._aliases is not None:
            rewrite = self._aliases.rewrite
            q = rewrite(q[0]), rewrite(q[1]), rewrite(q[2])
        # Reduced records only certify forced answers. Even a three-way answer
        # from an ordinary graph here requires fallback on the original facts.
        signs = Revisit(self._facts[: self._initial] + ties)._second(q, deadline)
        return signs if signs and len(signs) == 1 else None


def _extra(facts: list[Decision], index: marks.Marks) -> list[Decision]:
    """Prove coincidences between a nested Entity and another participant."""
    pairs: set[tuple[int, Point]] = set()
    for p, x, y, v in facts:
        if v:
            continue
        trees = [q for q in (p, x, y) if isinstance(q, tuple)]
        for t in trees:
            for m in trees:
                if t != m:
                    pairs.update(
                        (b, m) for b in geometry._entities(t) - geometry._entities(m)
                    )
    return [
        (b, m, (b, m), 0)
        for b, m in pairs
        if Substitution.valid(b, m, (b, m))
        and not marks._reduce(geometry._row(b, m, b), index.basis)
    ]


class Expanded(Integrated):
    """Include constituent Entities when searching the given ties for aliases."""

    @override
    def _prepare(self) -> None:
        index = marks.Marks(self._original)
        facts = self._original
        aliases = Substitution(facts + _extra(facts, index), index=index)
        if aliases.changed and aliases.safe:
            self._aliases = aliases
            facts = aliases.facts
        self._record(facts)
        for fact in self._facts:
            self._graph.decision(*fact)
        self._ready = True


def sample(seed: int, mode: str) -> Case:
    """Generate a Main Street variant with a hidden or direct midpoint.

    M=(A,C), N=(B,M). In hidden, D and (D,B) tie M and N, so B ties
    them, forcing B=M. Direct supplies B's tie instead of the pair's.
    B also ties D and E, and A favors D. Thus C favors E. A drawing is
    A,B,C,D,E = -2,0,2,-5,5. On a miss D and (D,A) tie M and B. A,B,C
    = -2,0,2 and D = 1,6,7 witness all three answers for C comparing A,D.
    """
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    a, b, c, d, e = rng.sample(range(5), 5)
    m = (a, c) if rng.randrange(2) else (c, a)
    n = (b, m)
    subject: Point = (d, b) if mode == "hidden" else b
    facts: list[Decision] = [
        (d, m, n, 0),
        (subject, m, n, 0),
        (b, d, e, 0),
        (a, d, e, -1),
    ]
    x, y = d, e
    if mode == "miss":
        facts = [(d, m, b, 0), ((d, a), m, b, 0)]
        x, y = a, d
    rng.shuffle(facts)
    for i, (p, left, right, v) in enumerate(facts):
        if rng.randrange(2):
            facts[i] = p, right, left, -v
    sign = 1
    if rng.randrange(2):
        x, y, sign = y, x, -1
    answer = frozenset({-1, 0, 1} if mode == "miss" else {sign})
    return Case(facts, [(c, x, y)], [answer], complete=True)


def suites() -> dict[str, Suite]:
    """Compare the four methods with one 250 ms budget including setup."""

    def timed(setup: Setup) -> Setup:
        return lambda case: Timed(setup, case)

    def suite(mode: str) -> Suite:
        return (
            lambda seed: sample(seed, mode),
            {
                "Hybrid": timed(
                    lambda c: geometry.Hybrid(c.facts, timeout_ms=BUDGET_MS)
                ),
                "Integrated": timed(lambda c: Integrated(c.facts)),
                "Revisit": timed(lambda c: Revisit(c.facts)),
                "Expanded": timed(lambda c: Expanded(c.facts)),
            },
        )

    return {mode: suite(mode) for mode in ("hidden", "direct", "miss")}


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31000)
