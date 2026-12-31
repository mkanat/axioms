"""Recompute shifted elections from scratch and check residual-horizon invariants."""

from __future__ import annotations

from collections import Counter, defaultdict
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.exchange.check.votes import read_donor, support

from .reader import confirmed

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.joint.exchange.check.votes import Donor, Record
    from ai.training.prose.joint.gap.check.replay import Words

    from .reader import Archive, Origin, Reading

TRACE = Struct("<9I")
STATUS = (
    "no_initial_claim",
    "prefix_changed",
    "alignment_lost",
    "longer_alignment",
    "unmarked",
    "other_position",
    "support_lost",
    "preserved",
)


def delay(first: Record) -> int:
    """Count unmarked leading words before the first required return."""
    return (first.mask & -first.mask).bit_length() - 1


def trace(case: Origin, row: Words, steps: dict[Words, Reading]) -> Words:
    """Classify the first return on the freely generated whole path."""
    q = case.prompt
    initial = steps[q].whole
    if not initial or not confirmed(initial):
        return (case.number, *([0] * 8))
    j = delay(initial)
    fields = (case.number, int(initial.exact_varied == 3), int(not initial.frequency))
    if row[32 : 32 + j] != row[68 : 68 + j]:
        return (*fields, 1, initial.length, 0, 0, 0, 0)
    vote = steps[q + row[68 : 68 + j]]
    length, record = vote.gap.length, vote.whole
    if length != initial.length + j:
        status = 2 if length < initial.length + j else 3
    elif not record:
        status = 4
    elif record.d != initial.d + j or not (record.mask & 1):
        status = 5
    else:
        status = 7 if confirmed(record) else 6
    return (
        *fields,
        status,
        initial.length,
        length,
        vote.one.length,
        record.place if record else 0,
        record.varied if record else 0,
    )


class Result(NamedTuple):
    """Winner after applying article and position conditions to the shifted sites."""

    offered: int
    d: int
    mask: int
    flags: int


def elect(prompt: Words, donors: list[Donor], h: int) -> Result:
    """Resolve equal counts using the original physical order."""
    raw = Counter(d.raw[:h] for d in donors).most_common(1)[0][0]
    key = Counter(d.marked[:h] for d in donors).most_common(1)[0][0]
    leader = next(d for d in donors if d.marked[:h] == key)
    bits = (1 << h) - 1
    mask = leader.mask & bits
    peers = [d for d in donors if d.d == leader.d and d.mask & bits == mask]
    flags = support(peers)[1] if mask else 0
    y = raw[0]
    if flags == 3:
        y = prompt[key[0]] if key[0] < 0 else key[0]
    return Result(y, leader.d, mask, flags)


def survivors(
    old: list[Donor],
    retained: list[Donor],
    first: Record,
    prompt: Words,
    tally: Counter[str],
) -> None:
    """Check which old keys can merge after consuming the unmarked words."""
    j = delay(first)
    prefix = prompt[-j:]
    direct = {a.p + j: a for a in old if a.raw[:j] == prefix}
    if sorted(direct) != [a.p for a in retained]:
        raise ValueError("Original voter membership changed")
    groups: dict[Words, set[Words]] = defaultdict(set)
    for now in retained:
        prior = direct[now.p]
        if (prior.d + j, prior.mask >> j) != (now.d, now.mask & ((1 << (6 - j)) - 1)):
            raise ValueError("Return marks moved relative to the surviving words")
        groups[now.marked[: 6 - j]].add(prior.marked)
    merged = any(len(v) > 1 for v in groups.values())
    winner = next(a for a in old if a.p == first.site)
    if any(a.raw[:j] != prefix for a in old if a.marked == winner.marked):
        raise ValueError("A supporter of the original marked reply was dropped")
    unchanged = Counter(a.marked[: 6 - j] for a in retained).most_common(1)[0][0]
    moved = next(a for a in retained if a.p == first.site + j)
    if not merged and unchanged != moved.marked[: 6 - j]:
        raise ValueError("Original winner lost without any merger")
    residual = elect(prompt, retained, 6 - j)
    varied = first.exact_varied == 3
    kept = residual.flags == 3 and residual.d == first.d + j and residual.mask & 1
    if varied and not merged and not kept:
        raise ValueError("Varied original key lost support without a merger")
    tally["old_residual"] += 1
    tally["old_merged_keys"] += merged
    tally["old_winner_changed"] += unchanged != moved.marked[: 6 - j]
    tally["old_varied_no_merge"] += varied and not merged
    tally["old_confirmed"] += bool(kept)


def comparisons(
    source: Archive,
    case: Origin,
    row: Words,
    votes: dict[Words, Reading],
    tally: Counter[str],
) -> Iterator[tuple[str, ...]]:
    """Rebuild four votes from independent intact intervals at the longer width."""
    first = votes[case.prompt].whole
    if not case.flags & 2 or not first or not confirmed(first) or not delay(first):
        return
    j = delay(first)
    prefix = row[32 : 32 + j]
    prompt = case.prompt + prefix
    original = [
        read_donor(source, s)
        for s in source.placements(case.prompt, votes[case.prompt].one.length)
    ]
    state = trace(case, row, votes)
    sites = source.align(prompt, first.length + j)
    if any(s.distance <= j for s in sites):
        raise ValueError("A new disagreement would imply a longer earlier exact match")
    for add in (0, 1):
        candidates = [s for s in sites if s.distance > j + 1 - add]
        best = max(s.length for s in candidates)
        group = [read_donor(source, s) for s in candidates if s.length == best]
        if not add:
            survivors(original, group, first, prompt, tally)
        for horizon in (6, 6 - j):
            v = elect(prompt, group, horizon)
            same = row[68 : 68 + j] == prefix
            kept = v.flags == 3 and v.d == first.d + j and bool(v.mask & 1)
            yield tuple(
                map(
                    str,
                    (
                        case.number,
                        j,
                        state[1],
                        state[2],
                        STATUS[state[3]],
                        state[6],
                        add,
                        "six" if horizon == 6 else "rest",
                        int(best > first.length + j),
                        len(group),
                        first.x,
                        int(same),
                        v.offered,
                        int(kept),
                        row[68 + j],
                        first.d,
                        v.d,
                        v.mask,
                        v.flags,
                    ),
                )
            )
