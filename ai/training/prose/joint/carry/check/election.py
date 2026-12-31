"""Recount all the active donors and the twelve succeeding choices per rule."""

from __future__ import annotations

from collections import Counter
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from .sites import BALLOT, WITNESS, Source, varied

if TYPE_CHECKING:
    from .sites import Evidence, Words

GROUPS = (
    "designated",
    "free",
    "unlinked",
    "strict",
    "incidental",
    "other",
    "exact",
    "donor",
)
METHODS = (*GROUPS, "donor_replace", "after_vote", "always", "supported")
REUSE = {
    "donor_replace": "donor",
    "after_vote": "designated",
    "always": "designated",
    "supported": "designated",
}
type Groups = dict[str, list[Source]]


class Issue(NamedTuple):
    """Participants in each vote before using any author's words."""

    fixed_x: int
    fixed_y: int
    groups: Groups
    witnesses: bytes


def active(e: Evidence) -> Issue:
    """Build seven conditions directly from the physical donor observations."""
    x = e.win.x
    fixed = list(e.opening.words[-e.length :]) + list(e.inserted[: e.extra - 1])
    del fixed[e.length - e.win.d]
    groups: Groups = {name: [] for name in GROUPS}
    n_y = 0
    articles = bytearray()
    for s in e.src:
        if s.x != x or s.raw[: e.extra - 1] != e.inserted[: e.extra - 1]:
            continue
        last = s.raw[e.extra - 1]
        if last in {0, x}:
            continue
        tags: set[str] = set()
        if s.d == e.win.d:
            tags.add("free")
            if last == s.y:
                tags.add("designated")
                n_y += s.y in fixed
                tags.add("incidental" if x in fixed or s.y in fixed else "strict")
                if s.marked == e.win.marked:
                    tags.add("exact")
                if s == e.win:
                    tags.add("donor")
            else:
                tags.add("unlinked")
        elif last == s.y:
            tags.add("other")
        if tags:
            mask = sum(1 << GROUPS.index(label) for label in tags)
            for label in tags:
                groups[label].append(s)
            articles.extend(WITNESS.pack(s.p, s.d, s.y, s.article, mask))
    if groups["donor"] != [e.win] or not groups["exact"]:
        raise ValueError("Original donor was lost")
    return Issue(fixed.count(x), n_y, groups, bytes(articles))


class Reply(NamedTuple):
    """A twelve-position proposal including original and final witness totals."""

    initial: int
    surviving: int
    site: int
    y: int
    marks: int
    words: Words

    @property
    def fields(self) -> Words:
        """The file's exact order of unsigned integer fields."""
        return (*self[:5], *self.words)


def elect(rows: list[Source], method: str, extra: int) -> Reply:
    """Vote on address and literal identities separately, retaining exact ties by order."""
    if not rows:
        return Reply(0, 0, 0, 0, 0, (0,) * 12)
    survivors = sorted(rows)
    out = []
    for k in range(extra, extra + 12):
        mark = method == "always" or (
            method == "supported"
            and varied([s for s in survivors if s.raw[k] == s.y]) == 3
        )
        codes = [-1 if mark and s.raw[k] == s.y else s.raw[k] for s in survivors]
        winner = Counter(codes).most_common(1)[0][0]
        survivors = [
            s for s, code in zip(survivors, codes, strict=True) if code == winner
        ]
        out.append(winner)
        if winner == 0:
            break
    first = survivors[0]
    if method in {"donor_replace", "after_vote"}:
        out = [-1 if w == first.y else w for w in out]
    marks = sum(1 << i for i, w in enumerate(out) if w < 0)
    words = tuple(first.x if w < 0 else w for w in out) + (0,) * (12 - len(out))
    return Reply(len(rows), len(survivors), first.p, first.y, marks, words)


def ballots(e: Evidence, initial: Issue) -> dict[str, Reply]:
    """Recreate each direct and recursive control without the main writer."""
    votes = {
        name: elect(initial.groups[REUSE.get(name, name)], name, e.extra)
        for name in METHODS
    }
    if votes["donor_replace"].words[: 6 - e.extra] != e.inserted[e.extra :]:
        raise ValueError("Original donor cannot reconstruct the unspent words")
    return votes


def encode(e: Evidence, initial: Issue, votes: dict[str, Reply]) -> bytes:
    """Encode the full independently obtained vote for byte-by-byte comparison."""
    return BALLOT.pack(
        e.opening.i,
        e.extra,
        e.win.x,
        initial.fixed_x,
        initial.fixed_y,
        len(initial.witnesses) // WITNESS.size,
        *chain.from_iterable(v.fields for v in votes.values()),
    )
