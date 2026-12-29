"""Compare indexed Agreement and general propagation for repeated alternatives."""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Reproducible inputs.

from __future__ import annotations

from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations.agreement import Agreement
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.propagate import (
    Propagation,
    _shares,  # ruff: ignore[import-private-name]  # Canonical contribution keys.
)
from ai.inference.experiments.algorithms.propagation.relations import Relations

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite
    from ai.inference.experiments.algorithms.propagation.propagate import Shares


class _Shortcut:
    """Apply a sufficient rule first and use Linear on the original balanced record on a miss."""

    def __init__(self, facts: list[Decision]) -> None:
        self._facts = facts
        self._linear: Linear | None = None
        self.hits = 0

    def _result(self, sign: int | None, query: Query) -> frozenset[int]:
        if sign is not None:
            self.hits += 1
            return frozenset({sign})
        if self._linear is None:
            self._linear = Linear(self._facts)
        return self._linear.answer(*query)


class General(_Shortcut):
    """Use a shared Relations graph and Propagation index across a batch."""

    def __init__(self, facts: list[Decision]) -> None:
        """Load all comparably scaled graph edges before the first lookup."""
        super().__init__(facts)
        graph = Relations()
        self._known: dict[Query, int] = {}
        for p, x, y, v in facts:
            graph.decision(p, x, y, v)
            self._known[(p, x, y)] = v
            self._known[(p, y, x)] = -v
        self._propagation = Propagation(facts, graph)

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Reuse fully determined answers and request new ones on demand."""
        q = (p, x, y)
        if q not in self._known:
            for s, a, b, v in self._propagation.infer(q):
                self._known[(s, a, b)] = v
                self._known[(s, b, a)] = -v
        return self._result(self._known.get(q), q)


class _Names(Agreement):
    """Use Agreement's lookup alone on labels, skipping its linear fallback."""

    def sign(self, target: Point, a: int, b: int) -> int | None:
        """Restore the orientation of the original alternatives."""
        sign = self._lookup(target, min(a, b), max(a, b), set())
        return -sign if sign is not None and a > b else sign


class Indexed(_Shortcut):
    """Use arbitrary participant names as lookup keys for the earlier Agreement rules.

    A label represents one entire participant. Recursively expose both members
    only where both member questions are legal. Keep all others as atomic keys.
    Never submit these labels as independent points to a geometric solver.
    """

    def __init__(self, facts: list[Decision]) -> None:
        """Index each Collection once, preserving order independence."""
        super().__init__(facts)
        self._labels: dict[Shares, int] = {}
        self._shares: dict[Point, Shares] = {}
        self._parts: dict[int, tuple[int, int]] = {}
        self._entities: list[frozenset[int]] = []
        self._agreement = _Names([(*self._encode(p, x, y), v) for p, x, y, v in facts])

    def _label(self, p: Point) -> int:
        key = _shares(p, self._shares)
        if key not in self._labels:
            label = len(self._labels)
            self._labels[key] = label
            self._entities.append(frozenset(i for i, _ in key))
            # A single, fixed decomposition suffices for this shortcut.
            # If later proofs need another decomposition, fall back to Linear.
            if isinstance(p, tuple):
                self._parts[label] = self._label(p[0]), self._label(p[1])
        return self._labels[key]

    def _encode(self, p: Point, x: Point, y: Point) -> tuple[Point, int, int]:
        first, second = self._label(x), self._label(y)
        both = self._entities[first] | self._entities[second]

        def legal(subject: int) -> bool:
            # Three distinct participants satisfy Participation iff they
            # jointly contain at least three distinct Entities.
            return subject not in {first, second} and (
                len(both) >= 3 or len(both | self._entities[subject]) >= 3
            )

        def expose(subject: int) -> Point:
            if subject in self._parts:
                a, b = self._parts[subject]
                if legal(a) and legal(b):
                    return expose(a), expose(b)
            return subject

        return expose(self._label(p)), first, second

    def answer(self, p: Point, x: Point, y: Point) -> frozenset[int]:
        """Ask the indexed rules for a proof, falling back on the real record."""
        sign = self._agreement.sign(*self._encode(p, x, y))
        return self._result(sign, (p, x, y))


def generate(  # ruff: ignore[too-many-locals, too-many-arguments]  # Fix alternatives, subjects, and sampled group membership together.
    seed: int,
    *,
    hits: int,
    reverse: bool,
    overlap: bool,
    individual: bool = False,
    regrouped: bool = False,
) -> Case:
    """Give 32 subjects two fixed alternatives. Query 24 groups of four subjects.

    The Collection alternatives each have four equally weighted members.
    In overlap trials one member is shared by both alternatives and all
    subjects. Regrouped trials change the pairing of the first alternative
    between facts and queries, preserving its four equal contributions.
    In the overlap case each subject is that member paired with a fresh Entity.
    All questions balance, as every subject puts equal weight on each
    alternative's members. Each subject has an independent signed squared
    distance contrast. Move its fresh Entity along the line through the
    alternatives. Independent perpendicular coordinates preserve distinctness.
    In reverse trials, each partner has the opposite contrast, and the pair
    ties. A mix of opposing signs therefore allows all three answers.
    """
    rng = Random(seed)
    x: Point = 0 if individual else ((0, 1), (2, 3))
    y: Point = 1 if individual else ((4, 5), (0 if overlap else 6, 7))

    def member(i: int) -> Point:
        return (0, i) if overlap else i

    groups = [list(range(8, 24)), list(range(24, 40))]
    facts: list[Decision] = []
    for group, sign in zip(groups, (-1, 1), strict=True):
        for i in group:
            subject = member(i)
            if reverse:
                partner = member(i + 32)
                facts.extend([((subject, partner), x, y, 0), (partner, y, x, sign)])
            else:
                facts.append((subject, x, y, sign))
    rng.shuffle(facts)
    if regrouped:
        x = ((0, 2), (1, 3))
    rows: list[tuple[Query, frozenset[int]]] = []
    for j in range(24):
        side = rng.randrange(2)
        leaves = rng.sample(groups[side], 4)
        if j >= hits:
            leaves[rng.randrange(4)] = rng.choice(groups[1 - side])
        a, b, c, d = map(member, leaves)
        flip = rng.randrange(2)
        first, second = (x, y) if not flip else (y, x)
        expected = (
            frozenset({-1 if side == flip else 1})
            if j < hits
            else frozenset({-1, 0, 1})
        )
        rows.append(((((a, b), (c, d)), first, second), expected))
    rng.shuffle(rows)
    return Case(facts, [q for q, _ in rows], [s for _, s in rows], complete=True)


def suites() -> dict[str, Suite]:
    """Compare old, indexed, and graph-backed Agreement with linear arithmetic."""

    def suite(
        hits: int = 24,
        *,
        reverse: bool = True,
        overlap: bool = False,
        individual: bool = False,
        regrouped: bool = False,
    ) -> Suite:
        return (
            lambda seed: generate(
                seed,
                hits=hits,
                reverse=reverse,
                overlap=overlap,
                individual=individual,
                regrouped=regrouped,
            ),
            {
                "Linear": lambda c: Linear(c.facts),
                "Agreement": lambda c: Agreement(c.facts),
                "General": lambda c: General(c.facts),
                "Indexed": lambda c: Indexed(c.facts),
            },
        )

    return {
        "direct": suite(reverse=False),
        "reverse": suite(),
        "overlap": suite(overlap=True),
        "half": suite(12, overlap=True),
        "opposed": suite(0, overlap=True),
        "individual": suite(individual=True),
        "regrouped": suite(regrouped=True),
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), 31006)
