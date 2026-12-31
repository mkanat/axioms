"""Count identity outcomes per article, pair, shared description frame and reader."""

from __future__ import annotations

from itertools import combinations, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.replay.contrast import METHODS, PANELS
from ai.training.descriptions.checks.reading.replay.records import ratings, table

if TYPE_CHECKING:
    from ai.training.descriptions.checks.reading.replay.contrast import Contrast
    from ai.training.descriptions.checks.reading.replay.records import (
        Card,
        Folders,
        ReaderPages,
        Table,
        Votes,
    )

type Sides = set[tuple[int, int]]


def _accept(code: str) -> int:
    """Return a bit for each paragraph receiving full form, subject and evidence marks."""
    if code[0] == "0":
        return 0
    return int(code[1:3] == "22") + 2 * int(code[3:] == "22")


def _agreement(codes: list[list[str]]) -> tuple[int, ...]:
    masks = [(_accept(a), _accept(b)) for a, b in codes]
    return (
        len(codes),
        sum(a[0] == b[0] for a, b in codes),
        sum(a[1::2] == b[1::2] for a, b in codes),
        sum(a[2::2] == b[2::2] for a, b in codes),
        sum(x == y for x, y in masks),
        sum({x, y} == {1, 2} for x, y in masks),
        sum(x == y and x in {1, 2} for x, y in masks),
        sum(a == b for a, b in codes),
    )


def _readers(by_reader: dict[int, list[str]]) -> Table:
    rows: Table = {}
    for reader, codes in by_reader.items():
        values = list(map(_accept, codes))
        rows[(str(reader),)] = (
            len(codes),
            sum(c[0] == "1" for c in codes),
            *(values.count(mask) for mask in (1, 2, 3, 0)),
        )
    return rows


class Scores(NamedTuple):
    """Keep the sets that both articles must enter for a pair to qualify."""

    directions: tuple[int, ...]
    completed: set[int]
    own: set[int]
    unique: set[int]
    literal: set[int]


def _both(sides: Sides) -> set[int]:
    return {k for k, s in sides if s == 0 and (k, 1) in sides}


def _supports(
    votes: Votes,
    offers: dict[tuple[int, int], tuple[str, str]],
) -> dict[tuple[int, int], tuple[int, int]]:
    supports = {}
    for (k, s), (state, text) in offers.items():
        if state == "end" and text:
            codes = [_accept(c) for c in votes[(k, text)]]
            own = sum(bool(m & (1 << s)) for m in codes)
            other = sum(bool(m & (1 << (1 - s))) for m in codes)
            supports[(k, s)] = own, other
    return supports


def _directions(
    cases: list[Contrast], role: str, members: set[int], votes: Votes
) -> Scores:
    offers = {(k, s): cases[k].output(role, s) for k, s in product(members, range(2))}
    supports = _supports(votes, offers)
    own = {i for i, (x, _) in supports.items() if x == 2}
    unique = {i for i in own if supports[i][1] == 0}
    literal = {
        (k, s)
        for k, s in supports
        if (1 - 2 * s) * cases[k].margin(offers[(k, s)][1]) > 0
    }
    cells = list(supports.values())
    totals = (
        len(offers),
        len(supports),
        sum(not text for _, text in offers.values()),
        sum(state == "limit" for state, _ in offers.values()),
        len(own),
        len(unique),
        cells.count((2, 1)),
        cells.count((2, 2)),
        sum(x == 1 for x, _ in cells),
        cells.count((0, 2)),
        len(literal),
    )
    return Scores(
        totals, _both(set(supports)), _both(own), _both(unique), _both(literal)
    )


def lexical_coverage(
    completed: dict[int, tuple[int, int]], hit: set[int], different: set[int]
) -> tuple[int, ...]:
    """Separate exact ties from negative margins on pairs of finished descriptions."""
    zero = {k for k, margins in completed.items() if max(margins) <= 0}
    one = {k for k, margins in completed.items() if min(margins) <= 0 < max(margins)}
    tied = {k for k, margins in completed.items() if margins == (0, 0)}
    return (
        len(zero),
        len(one),
        len(zero & hit),
        len(one & hit),
        len(tied),
        len(tied & hit),
        len(tied & different),
        len(tied & different & hit),
    )


def _pairs(cases: list[Contrast], role: str, n: int, scores: Scores) -> tuple[int, ...]:
    same = 0
    exact: set[int] = set()
    different: set[int] = set()
    margins: dict[int, tuple[int, int]] = {}
    for k in scores.completed:
        output = [cases[k].output(role, s)[1] for s in range(2)]
        margins[k] = cases[k].margin(output[0]), -cases[k].margin(output[1])
        reference = [row.reference for row in cases[k].sides]
        same += int(output[0] == output[1])
        if output == reference:
            exact.add(k)
        if set(output).isdisjoint(reference):
            different.add(k)
    hit = scores.unique
    literal = scores.literal
    return (
        n,
        len(scores.completed),
        same,
        len(exact),
        len(different),
        len(scores.own),
        len(hit),
        len(exact & hit),
        len(different & hit),
        len(literal),
        len(hit - literal),
        len(literal - hit),
        *lexical_coverage(margins, hit, different),
    )


def _compare(
    members: set[int],
    first: set[int],
    second: set[int],
    seen: ReaderPages,
) -> tuple[int, ...]:
    a = members & first
    b = members & second
    drop = [len(a - rows) - len(b - rows) for rows in seen.values()] or [0]
    return (
        len(members),
        len(a & b),
        len(a - b),
        len(b - a),
        len(members - a - b),
        len(a) - len(b),
        min(drop),
        max(drop),
    )


def _frames(
    cases: list[Contrast], wins: dict[str, set[int]], seen: ReaderPages
) -> Table:
    direct = {k for k, c in enumerate(cases) if c.panel == "visible"}
    # Each absent case follows its own direct comparison. Lower both onto the same index.
    labels = {
        k
        for k in direct
        if all(
            x.reference == y.reference
            for x, y in zip(cases[k].sides, cases[k + 1].sides, strict=True)
        )
    }
    widths = {k for k in direct if cases[k].width == cases[k + 1].width}
    either = {
        j: rows | {k - 1 for k in rows if k - 1 in direct} for j, rows in seen.items()
    }
    groups = {
        "all": direct,
        "same_labels": labels,
        "same_widths": widths,
        "both": labels & widths,
    }
    return {
        (group, role): _compare(
            keys, hits, {k - 1 for k in hits if k - 1 in direct}, either
        )
        for group, keys in groups.items()
        for role, hits in wins.items()
    }


def _pools(cases: list[Contrast]) -> Table:
    counts: Table = {}
    for panel in PANELS:
        spans = [sum(c.width) for c in cases if c.panel == panel]
        counts[(panel,)] = (
            64,
            len(spans),
            min(spans, default=0),
            max(spans, default=0),
            sum(spans),
        )
    return counts


class Reports(NamedTuple):
    """A panel's comparisons keep the full anonymous pair as the unit."""

    agreement: Table
    directions: Table
    pairs: Table
    comparisons: Table
    frames: Table


def _counts(cases: list[Contrast], votes: Votes, seen: ReaderPages) -> Reports:
    agreement: Table = {}
    directions: Table = {}
    pairs: Table = {}
    comparisons: Table = {}
    hits = {role: set[int]() for role in METHODS}
    for panel in PANELS:
        members = {k for k, c in enumerate(cases) if c.panel == panel}
        if not members:
            continue
        agreement[(panel,)] = _agreement(
            [v for (k, _), v in votes.items() if k in members]
        )
        for role in METHODS:
            scores = _directions(cases, role, members, votes)
            directions[(panel, role)] = scores.directions
            pairs[(panel, role)] = _pairs(cases, role, len(members), scores)
            hits[role].update(scores.unique)
        for a, b in combinations(METHODS, 2):
            comparisons[(panel, a, b)] = _compare(members, hits[a], hits[b], seen)
    return Reports(
        agreement, directions, pairs, comparisons, _frames(cases, hits, seen)
    )


def verify_paired(
    folders: Folders,
    cases: list[Contrast],
    cards: list[Card],
    *,
    raw: bool,
) -> None:
    """Verify all shared-frame and identity reports after restoring display order."""
    path = folders.archive
    votes, seen, by_reader = ratings(folders, cards, paired=True, raw=raw)
    reports = _counts(cases, votes, seen)
    table(
        path / "pools.tsv",
        "panel requested pairs min_span max_span span_sum",
        _pools(cases),
    )
    table(
        path / "readers.tsv",
        "reader n form first_only second_only both neither",
        _readers(by_reader),
    )
    table(
        path / "agreement.tsv",
        "panel displays form both_subject both_evidence both_acceptance opposite agree_distinguish all",
        reports.agreement,
    )
    table(
        path / "directions.tsv",
        "panel role articles complete blank cut own own_only own_other_one own_other_both own_one opposite_only lexical",
        reports.directions,
    )
    table(
        path / "pairs.tsv",
        "panel role pairs complete same_text both_exact neither_text both_own both_own_only exact_and_own_only neither_and_own_only lexical readers_only lexical_only zero_positive one_positive zero_positive_success one_positive_success both_tied tied_success tied_neither tied_neither_success",
        reports.pairs,
    )
    comparison = "pairs both left_only right_only none net omit_min omit_max"
    table(
        path / "comparisons.tsv", f"panel left right {comparison}", reports.comparisons
    )
    table(path / "frames.tsv", f"subset role {comparison}", reports.frames)
