"""Check the vote groupings using negative integers for transferred positions."""

from __future__ import annotations

from collections import Counter
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.returns.checks.direct import ballot, spelled
from ai.training.prose.returns.checks.preflight import ROOT

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.returns.checks.direct import Ballot, Pair, Site, Words

DEST = ROOT / "prose" / "returns" / "checks"
METHODS = ("literal", "position", "mass", "written", "offset", "identity")
SIZE = Struct("<121I")


def ledger(data: str, split: str) -> Path:
    """Keep alternative proposals separate from the shared outputs."""
    return DEST / f"{data}.{split}.group"


class Option(NamedTuple):
    """A single donor's contribution under one way of counting."""

    source: Ballot
    key: Words
    output: Words
    actual: Words


def option(row: Ballot, prompt: Words, rule: str) -> Option:
    """Project a coordinate label to Mass, literal writing or a relative index."""
    p = row.pair
    actual = spelled(row.key, prompt)
    key = row.key
    if rule == "mass":
        key = tuple(-actual[k] if x < 0 else x for k, x in enumerate(key))
    if rule == "literal":
        key = row.plain
    if rule == "written":
        key = actual
    if rule == "offset":
        key = tuple(x + p.x if x < 0 else x for x in key)
    if rule == "identity" and p.flags & 4:
        key = tuple(
            -p.x - (j - p.h) - 1 if p.h <= j < p.h + p.w else x
            for j, x in enumerate(key)
        )
    return Option(row, key, row.plain if rule == "literal" else actual, actual)


def choose(active: list[Option], rule: str, *, columns: bool) -> tuple[Words, Words]:
    """Count one set of labels and preserve all supporters of the final choice."""
    fields = [slice(k, k + 1) for k in range(6)] if columns else [slice(0, 6)]
    ties = False
    for col in fields:
        counter = Counter(row.key[col] for row in active)
        best = counter.most_common(1)[0][0]
        ties |= sum(x == counter[best] for x in counter.values()) > 1
        active = [row for row in active if row.key[col] == best]
    vote = active[0]
    p = vote.source.pair
    marked = [
        rule != "literal"
        and (
            min(row.source.key) < 0
            or (rule == "identity" and bool(row.source.pair.flags & 4))
        )
        for row in active
    ]
    flags = (
        marked[0],
        any(marked),
        ties,
        bool(p.flags & 4),
        p.h + p.w > 6,
        vote.actual != vote.source.plain,
        any(row.output != vote.output for row in active),
        all(marked),
        vote.source.ambiguous,
    )
    field = sum(int(f) << i for i, f in enumerate(flags))
    return (p.origin, len(active), field, *vote.output), vote.actual


def verify(
    record: memoryview[int],
    sites: list[Site],
    offers: dict[int, list[Pair]],
    prompt: Words,
) -> None:
    """Check every recorded byte from independently found phrases."""
    n = sites[0].request

    if len(record) != 121 or record[0] != n:
        raise ValueError(("Unexpected grouped request", n))
    all_rows = [ballot(d, offers.get(d.origin, []), "joined") for d in sites]
    result = [n]
    for columns in (False, True):
        extra: Words = ()
        for rule in METHODS:
            rows = [option(row, prompt, rule) for row in all_rows]
            decision, late = choose(rows, rule, columns=columns)
            result.extend(decision)
            if rule == "literal":
                extra = late
        result.extend(extra)
    if tuple(result) != tuple(record):
        raise ValueError(("Group mismatch", n, result, tuple(record)))
