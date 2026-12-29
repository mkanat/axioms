"""Use Agreement from the leaves up and Reverse Agreement from known parents.

Assume a consistent, balanced record and a balanced question. Apply the
shortcuts for individual alternatives disjoint from the subject. Every
member question then satisfies Participation. Ask Linear on any miss.
"""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Reproducible inputs.

from __future__ import annotations

from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.linear import Linear

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite


def _eligible(p: Point, x: int, y: int) -> bool:
    if isinstance(p, int):
        return p not in {x, y}
    return _eligible(p[0], x, y) and _eligible(p[1], x, y)


class Agreement:
    """Search only the subquestions needed for a given query."""

    def __init__(self, facts: list[Decision], *, reverse: bool = True) -> None:
        """Index the known answers and the parent questions of each member."""
        self._facts = facts
        self._known: dict[tuple[Point, int, int], int] = {}
        self._parents: dict[tuple[Point, int, int], list[tuple[Point, int]]] = {}
        self._linear: Linear | None = None
        self.hits = 0
        for subject, a, b, v in facts:
            if (
                not isinstance(a, int)
                or not isinstance(b, int)
                or not _eligible(subject, a, b)
            ):
                continue
            x, y, sign = (a, b, v) if a < b else (b, a, -v)
            self._known[(subject, x, y)] = sign
            if reverse and isinstance(subject, tuple):
                first, second = subject
                self._parents.setdefault((first, x, y), []).append((second, sign))
                self._parents.setdefault((second, x, y), []).append((first, sign))

    def _lookup(
        self, p: Point, x: int, y: int, seen: set[tuple[Point, int, int]]
    ) -> int | None:
        key = (p, x, y)
        if key in self._known:
            return self._known[key]
        if key in seen:
            return None
        seen.add(key)
        if isinstance(p, tuple):
            a = self._lookup(p[0], x, y, seen)
            b = self._lookup(p[1], x, y, seen)
            if a is not None and b is not None and a * b >= 0:
                self._known[key] = a or b
                return a or b
        for sibling, parent in self._parents.get(key, ()):
            known = self._lookup(sibling, x, y, seen)
            if known is not None and (known == 0 or known != parent):
                self._known[key] = -known if known else parent
                return self._known[key]
        return None

    def answer(self, subject: Point, first: Point, second: Point) -> frozenset[int]:
        """Return every allowed answer, consulting the linear solver only as needed."""
        if (
            isinstance(first, int)
            and isinstance(second, int)
            and _eligible(subject, first, second)
        ):
            x, y = sorted((first, second))
            sign = self._lookup(subject, x, y, set())
            if sign is not None:
                self.hits += 1
                return frozenset({sign if first == x else -sign})
        if self._linear is None:
            self._linear = Linear(self._facts)
        return self._linear.answer(subject, first, second)


def _nested(leaves: list[int]) -> Point:
    a, b, c, d, e, f, g, h = leaves
    return (((a, b), (c, d)), ((e, f), (g, h)))


def generate(seed: int, *, hits: int, direct: bool = False) -> Case:
    """Generate 48 nested comparisons with a controlled number of local proofs.

    Give each of 64 subjects a strict preference for 0 or 1. For a hidden
    subject give a fresh partner the opposite preference and tie their pair.
    The 64 magnitudes vary independently, so conflicting signs in a group
    allow all three answers. Every group contains eight distinct subjects.
    """
    rng = Random(seed)
    groups = [list(range(2, 34)), list(range(34, 66))]
    facts: list[Decision] = []
    for group, v in zip(groups, (-1, 1), strict=True):
        for i in group:
            partner = i + 64
            facts.extend(
                (
                    ((partner, i), 0, 1, 0),
                    (i, 0, 1, v) if direct else (partner, 1, 0, v),
                )
            )
    rng.shuffle(facts)
    rows: list[tuple[Query, frozenset[int]]] = []
    for i in range(48):
        side = rng.randrange(2)
        leaves = rng.sample(groups[side], 8)
        if i >= hits:
            leaves[-1] = rng.choice(groups[1 - side])
        rng.shuffle(leaves)
        subject = _nested(leaves)
        first = rng.randrange(2)
        expected = (
            frozenset({-1 if side == first else 1})
            if i < hits
            else frozenset({-1, 0, 1})
        )
        rows.append(((subject, first, 1 - first), expected))
    rng.shuffle(rows)
    return Case(facts, [q for q, _ in rows], [r for _, r in rows], complete=True)


def suites() -> dict[str, Suite]:
    """Compare both rules with Agreement alone and with pure Linear."""

    def suite(hits: int, *, direct: bool = False) -> Suite:
        return (
            lambda seed: generate(seed, hits=hits, direct=direct),
            {
                "Linear": lambda c: Linear(c.facts),
                "Forward": lambda c: Agreement(c.facts, reverse=False),
                "Both": lambda c: Agreement(c.facts),
            },
        )

    return {
        "direct": suite(48, direct=True),
        "reverse": suite(48),
        "half": suite(24),
        "opposed": suite(0),
    }


if __name__ == "__main__":
    from ai.inference.experiments.algorithms.combinations.runner import run

    run(suites(), Path(__file__).with_suffix(".csv"), 27832)
