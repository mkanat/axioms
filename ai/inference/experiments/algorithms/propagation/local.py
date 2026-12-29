"""Propagate consequences of three-Entity decisions inside larger drawings.

Apply exact Triangle Inference separately to each triple containing an
unbalanced decision after cancellation. Every global drawing restricts to a
triangle satisfying those rows and any additional proven graph relations.
A sign missing locally is impossible globally. A surviving sign still needs
a global check unless consistency leaves only one sign.
"""

# ruff: file-ignore[private-member-access]  # Share Triangle's exact disk primitives.
from __future__ import annotations

from collections import defaultdict
from itertools import product
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.combinations import triangle

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision
    from ai.inference.experiments.algorithms.combinations.triangle import Triple
    from ai.inference.experiments.algorithms.propagation.relations import Relations

# AB² - AC², AB² - BC², AC² - BC², in sorted Entity order.
_TARGETS = ((1, -1, 0), (1, 0, -1), (0, 1, -1))


def _constraints(
    rows: list[tuple[Triple, int]], known: list[frozenset[int]]
) -> tuple[set[Triple], list[Triple], list[Triple]]:
    positive = set(triangle._AXES)
    zero: list[Triple] = []
    split: list[Triple] = []
    for target, signs in zip(_TARGETS, known, strict=True):
        if len(signs) == 1:
            rows.append((target, next(iter(signs))))
        elif len(signs) == 2:
            split.append(target if 1 in signs else triangle._negate(target))
    for row, sign in rows:
        if sign:
            positive.add(row if sign > 0 else triangle._negate(row))
        else:
            zero.append(row)

    return positive, zero, split


def _answers(
    rows: list[tuple[Triple, int]], known: list[frozenset[int]]
) -> list[set[int]]:
    """Split each incoming weak comparison into strict and equal cases."""
    positive, zero, split = _constraints(rows, known)
    result: list[set[int]] = [set() for _ in _TARGETS]
    for strict in product((True, False), repeat=len(split)):
        pos, eq = positive.copy(), zero.copy()
        for row, use_strict in zip(split, strict, strict=True):
            if use_strict:
                pos.add(row)
            else:
                eq.append(row)
        # The triangle solver assumes consistency. A speculative split
        # might have no solution even when the original record has one.
        if split:
            feasible = (
                triangle._slice(eq[0], pos, eq[1:]) if eq else triangle._strict(pos)
            )
            if not feasible:
                continue
        for i, target in enumerate(_TARGETS):
            if len(known[i]) == 1:
                result[i].update(known[i])
            else:
                result[i].update(triangle._solve(target, pos, eq))
    return result


def _groups(facts: list[Decision]) -> dict[Triple, list[tuple[Triple, int]]]:
    groups: dict[Triple, list[tuple[Triple, int]]] = defaultdict(list)
    for p, x, y, sign in facts:
        if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
            continue
        row = geometry._row(p, x, y)
        ids = {i for pair in row for i in pair}
        if len(ids) != 3:
            continue
        a, b, c = sorted(ids)
        coeff = row.get((a, b), 0), row.get((a, c), 0), row.get((b, c), 0)
        groups[(a, b, c)].append((coeff, sign))

    return groups


def consequences(
    facts: list[Decision], graph: Relations, *, weak: bool = True
) -> list[Decision]:
    """Make one pass over local triples, updating the graph in place.

    Seed the graph with other decisions beforehand. Return the new forced
    answers, omitting either orientation of an existing decision. For the
    strict-only control, weak=False suppresses two-answer conclusions.
    Repeat after graph changes to revisit triples processed earlier.
    """
    groups = _groups(facts)
    if not groups:
        return []
    individual: dict[Triple, int] = {}
    for p, x, y, sign in facts:
        if isinstance(p, int) and isinstance(x, int) and isinstance(y, int):
            individual[(p, x, y) if x < y else (p, y, x)] = sign if x < y else -sign
    forced: list[Decision] = []
    for (a, b, c), rows in groups.items():
        if not any(sum(row) for row, _ in rows):
            continue
        queries = ((a, b, c), (b, a, c), (c, a, b))
        known = [
            frozenset({individual[(p, x, y)]})
            if (p, x, y) in individual
            else graph.allowed((p, x), (p, y))
            for p, x, y in queries
        ]
        for (p, x, y), signs in zip(queries, _answers(rows, known), strict=True):
            if len(signs) == 1:
                value = next(iter(signs))
                if (p, x, y) not in individual:
                    forced.append((p, x, y, value))
            elif not weak:
                continue
            if 1 not in signs:
                graph.add((p, x), (p, y), strict=0 not in signs)
            if -1 not in signs:
                graph.add((p, y), (p, x), strict=0 not in signs)
    return forced
