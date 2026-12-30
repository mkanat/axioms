"""Check lossless reduction of individual Entity records and four-Entity bounds."""

from __future__ import annotations

import sys
from collections import Counter
from graphlib import TopologicalSorter
from itertools import combinations
from math import sumprod
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.collections import decisions
from ai.inference.collections.support import four_costs as four
from ai.inference.experiments.algorithms import cases, chains

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row
    from ai.inference.experiments.algorithms.chains import Pair

type Sheet = tuple[int, ...]


def _edge(row: Row) -> tuple[Pair, Pair]:
    p, a, b, v = row
    x, y = (min(p, a), max(p, a)), (min(p, b), max(p, b))
    return (y, x) if v > 0 else (x, y)


def _forest(facts: list[Row]) -> tuple[list[Row], dict[Pair, Pair]]:
    roots: dict[Pair, Pair] = {}

    def root(x: Pair) -> Pair:
        roots.setdefault(x, x)
        while x != roots[x]:
            roots[x] = roots[roots[x]]
            x = roots[x]
        return x

    ties: list[Row] = []
    for row in facts:
        a, b = map(root, _edge(row))
        if not row[-1] and a != b:
            roots[b] = a
            ties.append(row)
    return ties, {x: root(x) for x in roots}


def _reduce(facts: list[Row]) -> tuple[list[Row], list[Row], dict[Pair, Pair]]:
    ties, group = _forest(facts)
    direct: dict[Pair, dict[Pair, Row]] = {}
    for row in facts:
        if row[-1]:
            a, b = _edge(row)
            direct.setdefault(group[a], {}).setdefault(group[b], row)
    index = chains.Closure(facts)
    covers = [
        row
        for neighbors in direct.values()
        for b, row in neighbors.items()
        if not any(c != b and index.reachable(c, b) for c in neighbors)
    ]
    reduced = chains.Closure(ties + covers)
    if any(reduced.answer(p, a, b) != {v} for p, a, b, v in facts):
        raise ValueError("Lost an input decision")
    return ties, covers, group


def _witness(group: dict[Pair, Pair], covers: list[Row], collapse: Row | None) -> Sheet:
    """Use squared distances 1024 through 1029, identifying one cover's ends."""
    names = group.copy()
    if collapse:
        a, b = _edge(collapse)
        names = {d: group[a] if g == group[b] else g for d, g in names.items()}
    sort: TopologicalSorter[Pair] = TopologicalSorter()
    for d in names.values():
        sort.add(d)
    for row in covers:
        if row != collapse:
            a, b = _edge(row)
            sort.add(names[b], names[a])
    score = {g: 1024 + i for i, g in enumerate(sort.static_order())}
    return tuple(score[names[p]] for p in four.EDGES)


def _facts(sheet: Sheet) -> list[Row]:
    rows = []
    for (i, j), v in zip(four.INCIDENT, sheet, strict=True):
        x, y = map(set, (four.EDGES[i], four.EDGES[j]))
        rows.append(((x & y).pop(), (x - y).pop(), (y - x).pop(), v))
    return rows


def _rank(forms: list[Sheet]) -> int:
    """Use fraction-free elimination on six columns."""
    basis: dict[int, Sheet] = {}
    for form in forms:
        row = form
        for i, v in basis.items():
            row = tuple(x * v[i] - y * row[i] for x, y in zip(row, v, strict=True))
        if any(row):
            basis[next(i for i, x in enumerate(row) if x)] = row
    return len(basis)


def _sign(form: Sheet, point: Sheet) -> int:
    v = sumprod(form, point)
    return (v > 0) - (v < 0)


def _check_forms(
    sheet: Sheet, group: dict[Pair, Pair], covers: list[Row], forms: list[Sheet]
) -> None:
    base = _witness(group, covers, None)
    outside = [_witness(group, covers, row) for row in covers]
    # Double the lengths squared so half-unit perturbations and midpoints
    # can both be checked with integer arithmetic.
    inside = [tuple(2 * x + (x == g) for x in base) for g in sorted(set(base))]
    inside.extend(
        tuple(x + y for x, y in zip(a, b, strict=True))
        for a, b in combinations(outside, 2)
    )
    if any(four.individual(x) != sheet for x in [base, *inside]):
        raise ValueError("Invalid positive sample")
    if any(four.individual(x) == sheet for x in outside):
        raise ValueError("Invalid negative sample")

    ties: list[Sheet] = []
    blocked: set[int] = set()
    for form in forms:
        choice = _sign(form, base)
        if any(_sign(form, x) != choice for x in inside):
            continue
        excluded = [i for i, x in enumerate(outside) if _sign(form, x) != choice]
        if len(excluded) > int(choice != 0):
            raise ValueError("A surviving test excluded too many samples")
        blocked.update(excluded)
        if choice == 0:
            ties.append(form)
    if len(blocked) != len(covers) or _rank(ties) != 6 - len(set(base)):
        raise ValueError("Missing a necessary test in the menu")


def _check_size(sheet: Sheet, masks: dict[tuple[int, int], int], size: int) -> None:
    """Every restriction to one fewer answer still fits another sheet."""
    valid = [masks[(i, v)] for i, v in enumerate(sheet)]
    for choice in combinations(valid, size - 1):
        rows = choice[0]
        for bits in choice[1:]:
            rows &= bits
        if rows.bit_count() < 2:
            raise ValueError("Shorter individual description exists")


def four_entities() -> None:
    """Check all consistent labeled four-Entity answer sheets."""
    sheets = sorted({four.individual(o) for o in four.all_orders()})
    forms = [decisions.coefficients(4, q) for q in decisions.simple(4)]
    masks: dict[tuple[int, int], int] = {}
    totals: Counter[int] = Counter()
    for j, sheet in enumerate(sheets):
        for i, v in enumerate(sheet):
            masks[(i, v)] = masks.get((i, v), 0) | (1 << j)
    for sheet in sheets:
        ties, covers, group = _reduce(_facts(sheet))
        size = len(ties) + len(covers)
        totals[size] += 1
        _check_size(sheet, masks, size)
        _check_forms(sheet, group, covers, forms)
    print(
        "sheets, simple tests, counts by minimum",
        len(sheets),
        len(forms),
        sorted(totals.items()),
    )


def words(path: Path) -> None:
    """Count decisions saved by exact reduction of the original record."""
    rows = cases.words(path)
    ties, covers, groups = _reduce(rows)
    print(
        "rows, distances, groups, ties, covers, total",
        len(rows),
        len(groups),
        len(set(groups.values())),
        len(ties),
        len(covers),
        len(ties) + len(covers),
    )
    keep = set(ties + covers)
    print(
        "removed row numbers, one-based without header",
        [i for i, r in enumerate(rows, 1) if r not in keep],
    )


if __name__ == "__main__":
    four_entities()
    words(Path(sys.argv[1]))
