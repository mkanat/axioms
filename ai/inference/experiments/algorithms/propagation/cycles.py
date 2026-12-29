"""Compare individual and two-member subjects against one fixed pair of outsiders.

Set t_i = d(i,X)^2 - d(i,Y)^2. Every pair judgment constrains the sign
of t_i + t_j. Store the order between t_i and -t_j and also its reflection
between t_j and -t_i. For an individual, use i=j. This graph includes ties.
For example, pair ties along an odd cycle imply t_i = -t_i = 0 throughout.

A path settles a comparison. Without one, also check both members' own signs.
Adding t_i < -t_j and its reflection can create a cycle only by using one
new edge (already ruled out by the path check) or both (paths -t_i <= t_i
and -t_j <= t_j). The latter is handled by the member check. Reversing both
edges works the same way. If both strict answers remain possible, so does
their tie. For any acyclic assignment after contracting ties, subtract the
rank of each negative vertex from its positive partner. Every recorded order
survives because its reflection is present too. Any real t_i can be realized
by placing i along the line of X and Y and giving it a private perpendicular
coordinate to preserve distinctness.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded experiments.
from __future__ import annotations

from itertools import combinations, pairwise
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.combinations.agreement import Agreement
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.general_agreement import General

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query, Row
    from ai.inference.experiments.algorithms.combinations.runner import Suite

_ALL = frozenset((-1, 0, 1))


def _members(p: Point, x: Point, y: Point) -> tuple[int, int]:
    if not isinstance(x, int) or not isinstance(y, int) or x == y:
        raise ValueError("Expected distinct individual alternatives")
    if isinstance(p, int):
        if p not in {x, y}:
            return p, p
    else:
        i, j = p
        if isinstance(i, int) and isinstance(j, int) and len({i, j, x, y}) == 4:
            return i, j
    raise ValueError("Expected an individual or a pair disjoint from both alternatives")


def _edge(i: int, j: int, sign: int) -> Row:
    # Reuse the distance graph as an ordinary order graph. Its nodes here
    # are (0,4*i+1) for t_i and (0,4*i+2) for -t_i, including negative IDs.
    return 0, 4 * i + 1, 4 * j + 2, sign


class Signed:
    """Solve a consistent fixed-alternative record using a reflected order graph."""

    def __init__(self, facts: list[Decision], *, closure: bool = False) -> None:
        """Validate the whole record and index its signed comparisons."""
        self._xy = facts[0][1:3] if facts else None
        edges: list[Row] = []
        for p, x, y, v in facts:
            i, j = _members(p, x, y)
            sign = v * self._orientation(x, y)
            edges.append(_edge(i, j, sign))
            if i != j:
                edges.append(_edge(j, i, sign))
        self._graph = Closure(edges) if closure else Search(edges)

    def _orientation(self, x: Point, y: Point) -> int:
        if self._xy is None or self._xy == (x, y):
            return 1
        if self._xy == (y, x):
            return -1
        raise ValueError("Expected the same alternatives throughout")

    def _sign(self, i: int, j: int) -> int | None:
        signs = self._graph.answer(0, 4 * i + 1, 4 * j + 2)
        return next(iter(signs)) if len(signs) == 1 else None

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Check direct paths first, then independent restrictions relative to zero."""
        i, j = _members(p, x, y)
        orientation = self._orientation(x, y)
        sign = self._sign(i, j)
        if sign is None:
            if i == j:
                return _ALL
            a = self._sign(i, i)
            b = self._sign(j, j)
            if a is None or b is None or a * b < 0:
                return _ALL
            sign = a or b
        return frozenset({sign * orientation})


def generate(seed: int, suite: str) -> Case:
    """Use 56 decisions, 40 questions (one for 'one') and independent exact answers.

    The odd and even trials use disjoint rings of seven or eight subjects,
    asking only unrecorded individual questions. An even ring alternates two
    opposite scores with freely chosen magnitude and orientation. In strict
    trials the reflected vertices form a strictly increasing alternating
    chain. Query distant pairs of opposite parity. In the direct control
    every individual answer is given, and only pair answers are requested.
    The unanimous control allows only ties and a shared preference.
    """
    rng = Random(seed)
    labels = rng.sample(range(2, 59), 57)
    facts: list[Decision] = []
    targets: list[tuple[Point, frozenset[int]]] = []
    if suite in {"odd", "even", "one"}:
        width = 8 if suite == "even" else 7
        for k in range(0, 56, width):
            ring = labels[k : k + width]
            for i, j in pairwise([*ring, ring[0]]):
                facts.append(((i, j), 0, 1, 0))
        for i in rng.sample(labels[:56], 1 if suite == "one" else 40):
            targets.append((i, _ALL if width == 8 else frozenset({0})))
    elif suite == "strict":
        for k, pair in enumerate(pairwise(labels)):
            facts.append((pair, 0, 1, 1 if k % 2 else -1))
        choices = [
            (i, j) for i, j in combinations(range(57), 2) if j - i > 1 and (j - i) % 2
        ]
        for i, j in rng.sample(choices, 40):
            targets.append(((labels[i], labels[j]), frozenset({1 if i % 2 else -1})))
    elif suite in {"direct", "unanimous"}:
        options = (-1, 0, 1) if suite == "direct" else (-1, 0)
        signs = {i: rng.choice(options) for i in labels[:56]}
        facts.extend((p, 0, 1, v) for p, v in signs.items())
        for i, j in rng.sample(list(combinations(signs, 2)), 40):
            a, b = signs[i], signs[j]
            targets.append(((i, j), _ALL if a * b < 0 else frozenset({a or b})))
    else:
        raise ValueError(suite)
    rng.shuffle(facts)
    facts = [
        (p, y, x, -v) if rng.randrange(2) else (p, x, y, v) for p, x, y, v in facts
    ]
    questions: list[Query] = []
    expected: list[frozenset[int]] = []
    for p, values in targets:
        swap = rng.randrange(2)
        questions.append((p, swap, 1 - swap))
        expected.append(frozenset(-v for v in values) if swap else values)
    return Case(facts, questions, expected, complete=True)


def _suite(name: str) -> Suite:
    return (
        lambda seed: generate(seed, name),
        {
            "Linear": lambda c: Linear(c.facts),
            "Agreement": lambda c: Agreement(c.facts),
            "General": lambda c: General(c.facts),
            "Search": lambda c: Signed(c.facts),
            "Closure": lambda c: Signed(c.facts, closure=True),
        },
    )


def suites() -> dict[str, Suite]:
    """Compare two graph indexes with direct Linear and two Agreement front ends."""
    return {
        name: _suite(name)
        for name in ("odd", "even", "strict", "direct", "one", "unanimous")
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31014)
