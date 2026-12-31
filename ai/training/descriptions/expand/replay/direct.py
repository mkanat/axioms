"""Enumerate the two rows of every small article and their continuations.

The reference reader needs no indexes. Integer tuples represent written
Masses. It compares every pair of outside intervals, every prose position
and every eligible ballot in article order.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from itertools import takewhile
from typing import NamedTuple

from ai.training.descriptions.expand.ledger import MISSING, Decisions, Entry

type Row = tuple[int, ...]
type Articles = Sequence[tuple[Row, Row]]
type Rank = tuple[int, int, int]
HORIZON = 6
PAD = (0,) * HORIZON
PASS = Entry(MISSING, 0, 0, 0, 0, 0, 0, 0, 0, 0, MISSING, 0, 0, (MISSING,) * HORIZON)


def _description(given: Row, source: Row) -> tuple[int, int] | None:
    # Retain the most outside positions, then the widest shorter side,
    # finally the leftmost possible substitution.
    width = min(len(given), len(source))
    sides = [
        (a, b)
        for a in range(width)
        for b in range(width - a)
        if a + b > 0
        and max(len(given), len(source)) - a - b <= 6
        and given[:a] == source[:a]
        and given[len(given) - b :] == source[len(source) - b :]
    ]
    return max(sides, key=lambda p: (sum(p), min(p), -p[0]), default=None)


class Change(NamedTuple):
    """Associate a proposed exchange with its training article."""

    donor: int
    left: int
    new: Row
    old: Row


def _articles(rows: Articles, given: Row, *, mask: bool) -> list[Change]:
    exact = [Change(i, 0, (), ()) for i, (d, _) in enumerate(rows) if d == given]
    if exact and not mask:
        return exact
    changed = []
    for i, (d, _) in enumerate(rows):
        if d == given:
            continue
        sides = _description(given, d)
        if sides is not None:
            a, b = sides
            changed.append(Change(i, a, given[a : len(given) - b], d[a : len(d) - b]))
    width = min((len(c.new) for c in changed), default=0)
    return [c for c in changed if len(c.new) == width]


class Passage(NamedTuple):
    """Track the source boundary corresponding to each new cut."""

    words: Row
    positions: Row
    original_cuts: Row


def _exchange(row: Row, c: Change, start: int) -> Passage:
    # At any boundary inside an inserted interval, retain the same
    # within-interval offset, up to the old width. At its end, use
    # the old interval's end even if that was farther away.
    words = list(row[:start])
    positions = []
    cuts = list(range(start + 1))
    i = start
    while i < len(row):
        if c.old and row[i : i + len(c.old)] == c.old:
            positions.append(len(words))
            words.extend(c.new)
            cuts.extend(i + min(j, len(c.old)) for j in range(1, len(c.new)))
            i += len(c.old)
        else:
            words.append(row[i])
            i += 1
        cuts.append(i)
    return Passage(tuple(words), tuple(positions), tuple(cuts))


def _proposal(c: Change, cut: int, p: Passage, width: int, mode: int) -> Entry:
    in_view = [
        max(0, i - cut)
        for i in p.positions
        if i < cut + HORIZON and i + len(c.new) > cut
    ]
    reply = p.words[cut : cut + HORIZON]
    return Entry(
        c.donor,
        c.left,
        len(c.new),
        len(c.old),
        cut,
        mode,
        width,
        1,
        1,
        0,
        min(in_view, default=MISSING),
        int(any(i < cut for i in p.positions)),
        0,
        (reply + PAD)[:HORIZON],
    )


def _rank(opening: Row, available: Row) -> Rank:
    matches = [
        x == y for x, y in zip(reversed(opening), reversed(available), strict=False)
    ]
    width = sum(takewhile(bool, matches))
    return (width, sum(matches), -abs(len(opening) - len(available)))


def _elect(rows: Articles, table: list[Entry], *, column: bool) -> Entry:
    # Counter preserves the first witness, resolving ties in page and
    # position order. Every vote retains its full history of earlier ties.
    survivors = table
    tied = False
    first = 0
    for j in range(HORIZON if column else 1):
        group = 1 if column else HORIZON
        counts = Counter(r.response[j : j + group] for r in survivors)
        chosen, n = counts.most_common(1)[0]
        if not j:
            first = n
        tied |= list(counts.values()).count(n) > 1
        survivors = [r for r in survivors if r.response[j : j + group] == chosen]
        if n == 1 or not chosen[0]:
            break
    pick = survivors[0]
    varied = False
    if pick.position != MISSING:
        a = pick.left
        words = {
            rows[r.donor][0][a : a + r.removed]
            for r in table
            if r.position == pick.position
            and r.left == a
            and r.inserted == pick.inserted
        }
        varied = len(words) > 1
    return pick._replace(
        sites=len(table), votes=first, tied=int(tied), varied=int(varied)
    )


def _literal(rows: Articles, opening: Row) -> list[Entry]:
    k = len(opening)
    proposed = []
    fallback = []
    for page, (_, words) in enumerate(rows):
        if not words:
            continue
        c = Change(page, 0, (), ())
        p = Passage(words, (), ())
        if k <= min(8, len(words)):
            fallback.append(_proposal(c, k, p, 0, 0))
        for cut in range(1, len(words) + 1):
            width = min(42, _rank(opening, words[:cut])[0])
            if width:
                proposed.append(_proposal(c, cut, p, width, 0))
    maximum = max((e.suffix for e in proposed), default=0)
    return [e for e in proposed if e.suffix == maximum] or fallback


def _paired(
    rows: Articles, opening: Row, changes: list[Change], mode: int
) -> list[Entry]:
    # Mode 0 aligns literal paragraphs, 1 substitutes after aligning,
    # 2 aligns the already substituted paragraph. Use a separate search
    # for each mode and examine every possible cut, even in short rows.
    candidates = []
    k = len(opening)
    for c in changes:
        words = rows[c.donor][1]
        passage = _exchange(words, c, 0) if mode == 2 else Passage(words, (), ())
        ranks = {}
        for j in range(len(passage.words) + 1):
            score = _rank(opening, passage.words[:j])
            if j == k or (k and score[0] and j <= k + 8):
                ranks[j] = score
        if ranks:
            cut = max(ranks, key=ranks.__getitem__)
            if mode == 1:
                passage = _exchange(words, c, cut)
            r = ranks[cut]
            candidates.append((r, _proposal(c, cut, passage, r[0], mode)))
    highest = max((r for r, _ in candidates), default=None)
    return [x for r, x in candidates if r == highest]


def _control(rows: Articles, entry: Entry, d: Row, *, late: bool = False) -> Entry:
    # Positions and support in these controls refer to the ballot that
    # nominated the donor. Only the spelling operation changes.
    if not entry.inserted:
        return entry
    old, p = rows[entry.donor]
    a = entry.left
    change = Change(
        entry.donor, a, d[a : a + entry.inserted], old[a : a + entry.removed]
    )
    cut = entry.cut
    if late:
        p = _exchange(p, change, cut).words
    elif entry.mode == 2:
        cut = _exchange(p, change, 0).original_cuts[cut]
    return entry._replace(
        cut=cut, mode=int(late), response=(p[cut : cut + HORIZON] + PAD)[:HORIZON]
    )


def replay(
    rows: Articles, number: int, d: Row, opening: Row, *, mask: bool
) -> Decisions:
    """Predict every ledger entry from tuples in physical source order."""
    choices = _articles(rows, d, mask=mask)
    k = len(opening)
    outside = len(d) - len(choices[0].new) if choices else 0
    exact = outside == len(d)
    plain = _literal(rows, opening)
    out = {
        "plain": _elect(rows, plain, column=False) if plain else PASS,
        "column": _elect(rows, plain, column=True) if plain else PASS,
    }
    position = [
        _proposal(c, k, Passage(rows[c.donor][1], (), ()), 0, 0)
        for c in choices
        if len(rows[c.donor][1]) >= k
    ]
    out["first"] = position[0] if position else out["plain"]
    for mode, name in enumerate(
        ("description", "aligned", "forward", "reciprocal"), -1
    ):
        pool = (
            position
            if mode == -1
            else _paired(rows, opening, choices, 0 if exact else mode)
        )
        out[name] = _elect(rows, pool, column=False) if pool else out["plain"]
        out[name + "_col"] = _elect(rows, pool, column=True) if pool else out["column"]
    out["fixed_forward"] = _control(rows, out["forward"], d)
    out["fixed_reciprocal"] = _control(rows, out["reciprocal"], d)
    out["late"] = _control(rows, out["aligned"], d, late=True)
    alternative = out["reciprocal"]
    out["confirmed"] = alternative if alternative.varied else out["aligned"]
    gap = out["plain"].suffix - alternative.suffix
    out["together"] = alternative if gap <= outside else out["plain"]
    out["backed"] = alternative if gap <= int(alternative.votes >= 2) else out["plain"]
    for ending, literal in (("", "plain"), ("_col", "column")):
        option = out["reciprocal" + ending]
        depth = out[literal].suffix
        for allowed, label in enumerate(("at_least", "near")):
            out[label + ending] = (
                option if option.suffix + allowed >= depth else out[literal]
            )
    return Decisions(number, k, len(choices), int(exact), outside, out)
