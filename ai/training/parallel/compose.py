"""Transfer more than one observed change into a row that is still open."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from typing import TYPE_CHECKING, Literal

from ai.training.parallel.align import (
    anchors,
    best,
    candidates,
    intervals,
    replace,
    winners,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.parallel.align import Match, Row, Span


type Filter = Literal["links", "loose", "oneway", "shared"]


def columns(a: Row, b: Row) -> set[Span]:
    """Keep the one-for-one differences at equal distances from Start."""
    return {((x,), (y,)) for x, y in zip(a, b, strict=False) if x != y}


def changes(a: Row, b: Row) -> set[Span]:
    """Also look inside equally wide changing Collections."""
    result = set(intervals(a, b, anchors(a, b)))
    for x, y in list(result):
        if len(x) == len(y):
            result.update(columns(x, y))
    return result


def sides(rows: tuple[Row, ...], origin: Row) -> Iterator[tuple[int, Row, Row]]:
    """Move the origin to a particular occurrence of a Collection."""
    for i, row in enumerate(rows):
        if origin[0] not in row:
            continue
        for pos, mass in enumerate(row):
            if mass == origin[0] and row[pos : pos + len(origin)] == origin:
                yield i, row[:pos], row[pos + len(origin) :]


@lru_cache(maxsize=256)
def links(rows: tuple[Row, ...], seed: Span, mode: Filter) -> frozenset[Span]:
    """Use a known substitution as corresponding origins in other records."""
    old = list(sides(rows, seed[0]))
    new = list(sides(rows, seed[1]))
    ranks: dict[tuple[int, int], tuple[int, int, int]] = {}
    for (i, (a, left, right)), (j, (b, before, after)) in product(
        enumerate(old), enumerate(new)
    ):
        if a == b:
            continue
        if mode == "shared":
            common = (Counter(left + right) & Counter(before + after)).total()
            if common:
                ranks[(i, j)] = common, -abs(len(left + right) - len(before + after)), 0
            continue
        ordered = len(anchors(left, before)) + len(anchors(right, after))
        if ordered:
            same = sum(
                x == y
                for u, v in ((left[::-1], before[::-1]), (right, after))
                for x, y in zip(u, v, strict=False)
            )
            delta = abs(len(left) - len(before)) + abs(len(right) - len(after))
            ranks[(i, j)] = same, ordered, -delta
    best_old: dict[int, tuple[int, int, int]] = {}
    best_new: dict[int, tuple[int, int, int]] = {}
    for (i, j), rank in ranks.items():
        best_old[i] = max(rank, best_old.get(i, rank))
        best_new[j] = max(rank, best_new.get(j, rank))
    inferred: set[Span] = set()
    for (i, j), rank in ranks.items():
        if mode != "loose" and rank < best_old[i]:
            continue
        if mode not in {"loose", "oneway"} and rank < best_new[j]:
            continue
        _, left, right = old[i]
        _, before, after = new[j]
        inferred.update(changes(left, before), changes(right, after))
    return frozenset(inferred)


def extend(
    rows: list[Row], known: set[Span], seeds: set[Span], mode: Filter = "links"
) -> set[Span]:
    """Infer one more set of links, keeping earlier assignments intact."""
    alternatives: dict[Row, set[Row]] = defaultdict(set)
    for x, y in known:
        alternatives[x].add(y)
    found: set[Span] = set()
    records = tuple(rows)
    for x, y in seeds:
        if len(alternatives[x]) == 1:
            found.update(links(records, (x, y), mode))
    return {(x, y) for x, y in found if x not in alternatives}


def compose(
    history: list[Row], prefix: Row, *, controls: bool = False
) -> dict[str, list[Row]]:
    """Compare direct, one-step and two-step continuation by substitution."""
    groups: dict[str, list[Row]] = {
        "columns": [],
        "split": [],
        "loose": [],
        "links": [],
        "twice": [],
    }
    if controls:
        groups.update(oneway=[], shared=[])
    for m in best(list(candidates(history, prefix)), ordered=True):
        template = history[m.index]
        visible, tail = template[: m.cut], template[m.cut :]
        other = history[: m.index] + history[m.index + 1 :]
        initial = changes(visible, prefix)
        loose = extend(other, initial, initial, "loose")
        first = extend(other, initial, initial)
        second = extend(other, initial | first, first)
        groups["columns"].append(replace(tail, columns(visible, prefix)))
        groups["split"].append(replace(tail, initial))
        groups["loose"].append(replace(tail, initial | loose))
        groups["links"].append(replace(tail, initial | first))
        groups["twice"].append(replace(tail, initial | first | second))
        if controls:
            for mode in ("oneway", "shared"):
                extra = extend(other, initial, initial, mode)
                groups[mode].append(replace(tail, initial | extra))
    return {name: winners(rows) for name, rows in groups.items()}


def corroborated(
    history: list[Row],
    prefix: Row,
    chosen: Match,
    proposed: Row,
    rule: Callable[[Row, Row], set[Span]],
) -> bool:
    """Check a direct proposal against a different row with a different ending."""
    old = history[chosen.index]
    for m in candidates(history, prefix):
        record = history[m.index]
        if record == old or chosen.last != m.last:
            continue
        tail = record[m.cut :]
        if (
            tail != old[chosen.cut :]
            and replace(tail, rule(record[: m.cut], prefix)) == proposed
        ):
            return True
    return False


def combine(
    history: list[Row],
    prefix: Row,
    m: Match,
    rule: Callable[[Row, Row], set[Span]],
) -> dict[str, Row]:
    """Check when a direct substitution should take precedence over extra links."""
    old = history[m.index]
    visible, tail = old[: m.cut], old[m.cut :]
    others = history[: m.index] + history[m.index + 1 :]
    initial = changes(visible, prefix)
    extra = extend(others, initial, initial)
    linked = replace(tail, initial | extra)
    direct = rule(visible, prefix)
    proposal = replace(tail, direct)
    stable = {(visible[i : i + 1], visible[i : i + 1]) for i, _ in m.positions}
    protected = direct | stable
    outside = {(x, y) for x, y in extra if not any(mass in visible for mass in x)}
    return {
        "pin": replace(tail, protected | extend(others, protected, direct)),
        "guard": replace(tail, direct | outside),
        "confirm": proposal
        if corroborated(history, prefix, m, proposal, rule)
        else linked,
        "direct": proposal if any(x[0] in tail for x, _ in direct) else linked,
    }


def mixed(history: list[Row], prefix: Row) -> dict[str, list[Row]]:
    """Compare seven ways of privileging changes visible in the prompt."""
    groups: dict[str, list[Row]] = {
        "direct": [],
        "columns-pin": [],
        "columns-guard": [],
        "columns-confirm": [],
        "split-pin": [],
        "split-guard": [],
        "split-confirm": [],
    }
    for m in best(list(candidates(history, prefix)), ordered=True):
        for family, rule in (("columns", columns), ("split", changes)):
            results = combine(history, prefix, m, rule)
            for name in ("pin", "guard", "confirm"):
                groups[f"{family}-{name}"].append(results[name])
            if family == "columns":
                groups["direct"].append(results["direct"])
    return {name: winners(rows) for name, rows in groups.items()}
