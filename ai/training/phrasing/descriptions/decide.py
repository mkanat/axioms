"""Test direct and learned origins separately, including changes to the name list."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.phrasing.descriptions.gather import MISSING
from ai.training.phrasing.evidence import CLOSE, EARLY
from ai.training.phrasing.placements import similar

if TYPE_CHECKING:
    from ai.training.phrasing.descriptions.align import Word
    from ai.training.phrasing.descriptions.gather import Answer, Survey

METHODS = (
    "described",
    "direct",
    "list_only",
    "score_only",
    "before",
    "count",
    "no_reverse",
    "original_names",
    "mirror",
    "no_start",
    "no_close",
    "no_ending",
    "stronger",
)


class Additions(NamedTuple):
    """Zero denotes no new spelling, including a redundant description."""

    after: int
    before: int
    count: int


def addition(words: list[str], cues: list[int], proposals: list[Word]) -> int:
    """Use at most one new spelling and avoid double-counting an existing match."""
    if proposals:
        code = proposals[0].code
        if not any(similar(words[code], words[c]) for c in cues):
            return code
    return 0


def additions(words: list[str], q: Survey) -> Additions:
    """Compare learning from each side and repetition alone."""
    return Additions(
        addition(words, q.cues, q.forward.ranked),
        addition(words, q.cues, q.backward.ranked),
        addition(words, q.cues, q.forward.frequent),
    )


class Rank(NamedTuple):
    """Each coordinate has an explicit position-based interpretation."""

    points: int
    aligned: int
    both: int
    ending: int
    closest: int
    first: int


def eligible(name: str, e: Answer, cues: list[int], learned: int) -> bool:
    """Require an opening match for a name found only by reverse search."""
    if name == "original_names":
        return e.original
    if name == "no_reverse":
        return e.local
    if e.local or any(e.positions[x].opening < EARLY for x in cues):
        return True
    return bool(
        name not in {"score_only", "direct"}
        and learned
        and e.positions[learned].opening < EARLY
    )


def rank(name: str, e: Answer, cues: list[int], learned: int) -> Rank:
    """Count opening descriptions, directed positions and support in other rows."""
    active = (
        [*cues, learned] if learned and name not in {"list_only", "direct"} else cues
    )
    score = int(e.at < MISSING) + int(e.back < MISSING)
    nearest = MISSING
    matched = False
    for i, x in enumerate(active):
        p = e.positions[x]
        d = p.after if name == "mirror" else p.before
        start = p.opening < EARLY and name != "no_start"
        matched |= start
        if name != "no_close":
            nearest = min(nearest, d)
        weight = 2 if i == 0 or x == learned else 1
        score += weight * (start + (d <= CLOSE and name != "no_close"))
    ending = e.ending if name != "no_ending" else 0
    score += (ending >= 3) + (e.outside.aligned >= 2) + (nearest <= 2)
    if name == "stronger":
        score += matched and e.back < 160
    return Rank(score, e.outside.aligned, e.outside.both, ending, -nearest, -e.at)


def methods(e: Answer, cues: list[int], learned: Additions) -> dict[str, Rank]:
    """Keep evidence for every alternative without using labels to choose one."""
    values: dict[str, Rank] = {}
    for name in METHODS:
        descriptor = {"count": learned.count, "before": learned.before}.get(
            name, learned.after
        )
        if eligible(name, e, cues, descriptor):
            values[name] = rank(name, e, cues, descriptor)
    return values


def winners(rows: dict[str, dict[str, Rank]]) -> dict[str, str]:
    """Preserve final ties. Propose the alphabetically first spelling."""
    chosen: dict[str, str] = {}
    for name in METHODS:
        pool = {y: r[name] for y, r in rows.items() if name in r}
        high = max(pool.values(), default=None)
        chosen[name] = "|".join(sorted(y for y, r in pool.items() if r == high))
    return chosen
