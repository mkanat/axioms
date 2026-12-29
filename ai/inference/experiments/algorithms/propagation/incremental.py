"""Append a decision before each query. Reuse forced results and surviving ties.

Every strategy expands each decision and distinct question once. Compare
recomputation with preserving just forced results, reusing unforced results
when a tie survives, and carrying a concrete tying drawing as well. Each
call sees only its new row and preceding rows, never future decisions.
Assume consistency throughout, including after each update.
"""

# ruff: file-ignore[private-member-access]  # Share Hybrid and Triangle primitives.
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded trials.
from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms import geometry as g
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.combinations.triangle import Triangle

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite


type Drawing = dict[g.Pair, Fraction]
_MODES = ("Restart", "Forced", "Reuse", "Witness")


def _witness(
    drawing: str, query: str, ids: list[int], deadline: float
) -> tuple[bool, Drawing]:
    """Check a four-point tie. Save the six squared distances if all are rational."""
    z3 = g.z3
    solver = z3.SolverFor("QF_NRA")
    solver.from_string(f"{drawing}(assert (= {query} 0))")
    solver.set(timeout=g._remaining(deadline))
    result = solver.check()
    if result == z3.unknown:
        raise TimeoutError(solver.reason_unknown())
    if result == z3.unsat:
        return False, {}
    model = solver.model()
    values: Drawing = {}
    for i, pair in enumerate(combinations(ids, 2)):
        value = model[z3.Real(f"d{i}")]
        if not z3.is_rational_value(value):
            return True, {}
        values[pair] = Fraction(value.numerator_as_long(), value.denominator_as_long())
    return True, values


def _survives(values: Drawing, updates: list[g.Decision]) -> bool:
    """Accept a surviving tie. If it fails, search for another."""
    for row, sign in updates:
        if not row.keys() <= values.keys():
            return False
        if sign * sum(weight * values[k] for k, weight in row.items()) <= 0:
            return False
    return True


def _independent(key: Query) -> bool:
    """Check independence of the target displacements by a nonzero minor."""
    p, x, y = (g._shares(point) for point in key)
    zero = Fraction(0)
    rows = [
        (x.get(k, zero) - p.get(k, zero), y.get(k, zero) - p.get(k, zero))
        for k in p.keys() | x.keys() | y.keys()
    ]
    return any(a * d != b * c for (a, b), (c, d) in combinations(rows, 2))


class Stream:
    """Answer each question after receiving one additional decision."""

    def __init__(self, facts: list[Decision], mode: str) -> None:
        """Start with no known answers. The iterator is the stream of updates."""
        self.mode = mode
        self.updates = iter(facts)
        self.rows: list[g.Decision] = []
        self.targets: dict[Query, g.Row] = {}
        self.forced: dict[Query, frozenset[int]] = {}
        self.reusable: dict[Query, frozenset[int]] = {}
        self.models: dict[Query, tuple[int, Drawing]] = {}
        self.hits = 0

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Consume exactly one decision. A new equality invalidates all unforced results."""
        deadline = perf_counter() + 1
        s, a, b, v = next(self.updates)
        self.rows.append((g._row(s, a, b), v))
        if v == 0:
            self.reusable.clear()
            self.models.clear()
        key = (p, x, y)
        if key in self.forced:
            return self.forced[key]
        if key not in self.targets:
            self.targets[key] = g._row(*key)
        result = self._solve(key, deadline)
        g._remaining(deadline)
        if len(result) == 1 and self.mode != "Restart":
            self.forced[key] = result
        elif self.mode in {"Reuse", "Witness"}:
            self.reusable[key] = result
        return result

    def _solve(self, key: Query, deadline: float) -> frozenset[int]:
        target = self.targets[key]
        if key in self.models:
            index, values = self.models.pop(key)
            if _survives(values, self.rows[index:]):
                self.hits += 1
                self.models[key] = (len(self.rows), values)
                return self.reusable[key]

        ids, kept = g._connected(target, self.rows)
        if len(ids) != 4 or (
            not sum(target.values()) and all(not sum(r.values()) for r, _ in kept)
        ):
            # pyrefly: ignore[protected-access]  # Reuse the triangle solver on prepared rows.
            return Triangle._infer(target, self.rows, deadline)
        return self._four(key, target, ids, kept, deadline)

    def _four(  # ruff: ignore[too-many-return-statements, too-many-branches]  # Separate answer-set cases.
        self,
        key: Query,
        target: g.Row,
        ids: list[int],
        kept: list[g.Decision],
        deadline: float,
    ) -> frozenset[int]:
        """Use Hybrid's tie-first method, with Triangle for smaller equality components."""
        reverse = {k: -v for k, v in target.items()}
        for row, sign in kept:
            if row == target:
                return frozenset({sign})
            if row == reverse:
                return frozenset({-sign})
        drawing, query, _ = g._system(ids, kept, target)
        if self.mode == "Witness":
            tied, values = _witness(drawing, query, ids, deadline)
            if values:
                self.models[key] = (len(self.rows), values)
        else:
            tied = g._possible(drawing, query, 0, deadline)
        old = self.reusable.get(key)
        if not tied:
            if old and len(old) == 2:
                return old - {0}
            first = g._possible(drawing, query, -1, deadline)
            return frozenset({-1 if first else 1})
        if old:
            return old
        ties = [entry for entry in kept if entry[1] == 0]
        # Without equalities, independent displacement vectors can have
        # arbitrary lengths under a change of inner product. After a tie
        # survives, strict preferences impose no further restrictions.
        if not ties and _independent(key):
            return frozenset({-1, 0, 1})
        if len(ties) < len(kept):
            remaining, ties = g._connected(target, ties)
            if len(remaining) == 3:
                # pyrefly: ignore[protected-access]  # Reuse the triangle solver on prepared rows.
                return Triangle._infer(target, ties, deadline)
            drawing, query, linear = g._system(remaining, ties, target)
            if linear:
                free = not ties or g._possible(
                    drawing, query, -1, deadline, linear=True
                )
                return frozenset({-1, 0, 1}) if free else frozenset({0})
        return frozenset(
            s for s in (-1, 0, 1) if s == 0 or g._possible(drawing, query, s, deadline)
        )


def _planted(seed: int, kind: str) -> cases.Case:
    """Query B about A and C. D ties A and B before the length ratio arrives.

    The ratio AB=AC/2 restricts B's answer to A or a tie. All the
    preferences involving D hold on A=(0,0), C=(2,0), B=(1,0), D=(.5,1.5)
    and survive rotating B and D slightly about A. Thus both answers remain.
    Force a preference by excluding B at the midpoint or force a tie by
    requiring it there. Randomly relabel, orient questions and order updates.
    """
    rng = Random(seed)
    a, b, c, d = rng.sample(range(4), 4)
    midpoint = (a, c)
    facts: list[Decision] = [(d, a, b, 0), (a, b, midpoint, 0)]
    extras: list[Decision] = [
        (a, b, d, -1),
        (d, a, c, -1),
        (a, d, c, -1),
        (b, a, d, -1),
        (c, a, d, -1),
        (c, b, d, -1),
    ]
    rng.shuffle(extras)
    facts.extend(extras)
    first, second, sign = (a, c, -1) if rng.randrange(2) else (c, a, 1)
    expected = [frozenset({-1, 0, 1})] + [frozenset({0, sign})] * (len(facts) - 1)
    if kind != "partial":
        index = rng.randint(3, 5)
        equality = kind == "equality"
        facts[index] = (c, midpoint, b, 0 if equality else -1)
        for j in range(index, len(facts)):
            expected[j] = frozenset({0 if equality else sign})
    return cases.Case(facts, [(b, first, second)] * len(facts), expected, complete=True)


def _mixed(seed: int, *, repeat: bool, size: int = 4) -> cases.Case:
    """Random nested questions from one integer drawing. Save its answer as a witness."""
    rng = Random(seed)
    n = 16 if size == 3 else 6
    rows = cases._random_decisions(rng, list(range(size)), n * 2)
    targets = [rows[n]] * n if repeat else rows[n:]
    return cases.Case(
        rows[:n],
        [(s, x, y) for s, x, y, _ in targets],
        [frozenset({v}) for *_, v in targets],
    )


def suites() -> dict[str, Suite]:
    """Update costs are included in answering time. The trial unit is a whole stream."""

    def make(mode: str) -> Setup:
        return lambda case: Stream(case.facts, mode)

    methods = {m: make(m) for m in _MODES}
    return {
        "partial": (lambda seed: _planted(seed, "partial"), methods),
        "forced": (lambda seed: _planted(seed, "forced"), methods),
        "equality": (lambda seed: _planted(seed, "equality"), methods),
        "repeated": (lambda seed: _mixed(seed, repeat=True), methods),
        "fresh": (lambda seed: _mixed(seed, repeat=False), methods),
        "triangle": (lambda seed: _mixed(seed, repeat=True, size=3), methods),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31005)
