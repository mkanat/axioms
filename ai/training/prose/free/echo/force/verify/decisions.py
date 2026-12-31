"""Re-elect each answer using explicit training occurrences and article sets."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from .source import padded

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .source import Candidate, Opening, Placement, Training, Words


RULES = (
    "copy",
    "seen",
    "any",
    "near",
    "halves",
    "visible",
    "exact",
    "intact",
    "varied",
    "elsewhere",
    "shift",
    "free",
    "first",
    "last",
    "majority",
)
LENSES = (
    "same",
    "any",
    "other",
    "near",
    "intact",
    "different",
    "aligned",
    "rotated",
    "bag",
    "edges",
)
GATES = ("two", "single", "unique", "sites", "open")
BASES = ("combined", "history", "strong", "one")


def flags(values: Iterable[bool]) -> int:
    """Encode a set of enabled alternatives using the shared field order."""
    return sum(1 << k for k, enable in enumerate(values) if enable)


def proposals(
    q: Opening, train: Training, sources: dict[Words, tuple[int, list[Placement]]]
) -> dict[str, Candidate]:
    """Check each rule at the nearest candidate before resolving collisions."""
    near = q.candidates[0]
    g, d, h = near.g, near.d, q.h
    count, sites = sources[g]
    observed = [s for s in sites if s.reply == g[h:]]
    matching = {s.gap for s in observed if s.s == d}
    supported = [
        c
        for c in q.candidates
        if any(s.s == c.d and s.reply == c.g[h:] for s in sources[c.g][1])
    ]
    enabled = {
        "copy": True,
        "seen": bool(count),
        "any": any(s.s <= 30 for s in observed),
        "near": any(abs(s.s - d) == 1 for s in observed),
        "halves": train.paired(g[:3], d) and train.paired(g[3:], d),
        "visible": any(s.s == d and len(s.reply) == 6 - h for s in sites),
        "exact": bool(matching),
        "intact": near.gap in matching,
        "varied": len(matching) >= 2,
        "elsewhere": bool(matching - {near.gap}),
        "shift": bool(matching),
        "free": bool(matching),
    }
    offers = {name: near for name, yes in enabled.items() if yes}
    if supported:
        offers["first"], offers["last"] = supported[0], supported[-1]
        votes = Counter(c.g[h:] for c in supported)
        answer, most = votes.most_common(1)[0]
        if most > len(supported) // 2:
            offers["majority"] = next(c for c in supported if c.g[h:] == answer)
    return offers


def trial(
    q: Opening, ordinary: list[Words], train: Training
) -> tuple[Words, list[Placement]]:
    """Rebuild the fixed-width choice ledger without reading cached answers."""
    near, h = q.candidates[0], q.h
    sources = {g: train.returns(g, h) for g in {c.g for c in q.candidates}}
    offers = proposals(q, train, sources)
    count, sites = sources[near.g]
    out = [
        q.n,
        h,
        int(near.d < 6),
        len(q.candidates),
        len(sources),
        int(near.head),
        count,
        *near.g,
        *chain.from_iterable(ordinary),
    ]
    for rule in RULES:
        if rule not in offers:
            out.extend((0,) * 5)
            continue
        selected = offers[rule]
        tail = selected.g[h - 1 : 5] if rule == "shift" else selected.g[h:]
        accepted = flags(rule == "free" or r[0] != 0 for r in ordinary)
        out.extend((selected.d, *padded(tail, 3), accepted))
    return tuple(out), sites


class Vote(NamedTuple):
    """A ranked article ballot and a separate raw occurrence ballot."""

    articles: Words
    occurrences: Words
    score: int
    count: int
    distinct: int

    def allowed(self) -> tuple[bool, ...]:
        """Allow a literal End winner with sufficient positive support."""
        a, b = self.articles[3:5]
        return a >= 2 and a > b, bool(a), a > b, bool(a), a >= 2 and a > b

    def record(self, ordinary: list[Words]) -> Words:
        """Check the support gate separately from protection of an ordinary End."""
        allowed = self.allowed()
        used = flags(
            yes and (r[0] != 0 or gate == "open")
            for gate, yes in zip(GATES, allowed, strict=True)
            for r in ordinary
        )
        return (
            *self.articles,
            *self.occurrences,
            self.score,
            self.count,
            self.distinct,
            flags(allowed),
            used,
        )


def elect(weighted: Iterable[tuple[int, Placement]]) -> Vote:
    """Retain the highest positive score, then count each article once per reply."""
    scored: dict[int, list[Placement]] = defaultdict(list)
    for weight, place in weighted:
        if weight > 0:
            scored[weight].append(place)
    if not scored:
        return Vote((0,) * 7, (0,) * 7, 0, 0, 0)
    maximum = max(scored)
    rows = scored[maximum]
    replies: dict[Words, list[Placement]] = defaultdict(list)
    for row in rows:
        replies[padded(row.reply, 3)].append(row)

    def leader(*, articles: bool) -> Words:
        rank: list[tuple[int, int, int, Words]] = []
        for reply, origins in replies.items():
            n = len({x.page for x in origins}) if articles else len(origins)
            p, s = min((x.p, x.s) for x in origins)
            rank.append((-n, p, s, reply))
        rank.sort()
        votes, p, s, reply = rank[0]
        return (*reply, -votes, -rank[1][0] if len(rank) > 1 else 0, p, s)

    return Vote(
        leader(articles=True), leader(articles=False), maximum, len(rows), len(replies)
    )


def agree(a: Words, b: Words) -> set[int]:
    """Identify all agreeing interval positions before suppressing a position."""
    return {i for i, pair in enumerate(zip(a, b, strict=True)) if pair[0] == pair[1]}


def edges(a: Words, b: Words) -> int:
    """Count every position strictly outside the first and last disagreements."""
    mismatches = set(range(len(a))) - agree(a, b)
    return min(mismatches) + len(a) - max(mismatches) - 1


def elections(
    c: Candidate, donors: list[Placement], same: list[Placement], other: list[Placement]
) -> dict[str, Vote]:
    """Vote separately for each proposed kind of alignment."""
    d, gap = c.d, c.gap
    rotated = gap[1:] + gap[:1]
    inventory = Counter(gap)
    return {
        "same": elect((1, x) for x in same),
        "any": elect((1, x) for x in donors if x.s <= 30),
        "other": elect((1, x) for x in donors if x.s <= 30 and x.s != d),
        "near": elect((1, x) for x in donors if abs(x.s - d) == 1),
        "intact": elect((1, x) for x in same if x.gap == gap),
        "different": elect((1, x) for x in other),
        "aligned": elect((len(agree(gap, x.gap)), x) for x in other),
        "rotated": elect((len(agree(rotated, x.gap)), x) for x in other),
        "bag": elect(((inventory & Counter(x.gap)).total(), x) for x in other),
        "edges": elect((edges(gap, x.gap), x) for x in other),
    }


def omissions(
    gap: Words, other: list[Placement], origin: Words, repeated: Words, aligned: Vote
) -> Words:
    """Withhold each position of a changed, nonrepeating proposal in turn."""
    choice = aligned.articles[:3]
    if not origin[0] or not aligned.count or choice in {repeated, origin}:
        return (0,) * 4
    agreements = [(agree(gap, x.gap), x) for x in other]
    changed = [0, 0]
    active = [0, 0]
    for i in range(len(gap)):
        revised = elect((len(matches - {i}), x) for matches, x in agreements)
        for gate in (0, 1):
            use = revised.allowed()[gate]
            if (
                aligned.allowed()[gate]
                and (revised.articles[:3] if use else origin) != choice
            ):
                changed[gate] += 1 << i
                if use:
                    active[gate] += 1 << i
    return (*changed, *active)


def vary(q: Opening, ordinary: list[Words], places: list[Placement]) -> Words:
    """Re-run all ten interval comparisons, including positional omissions."""
    c = q.candidates[0]
    both = [ordinary[0], ordinary[4]]
    repeated = padded(c.g[q.h :], 3)
    donors = [x for x in places if 6 <= x.s <= 31]
    same = [x for x in donors if x.s == c.d]
    other = [x for x in same if x.gap != c.gap]
    exact = any(padded(x.reply, 3) == repeated for x in same)
    parent = [repeated if exact and r[0] else r for r in both]
    votes = elections(c, donors, same, other)
    return (
        q.n,
        q.h,
        c.d,
        int(c.head),
        *c.g,
        *repeated,
        *chain.from_iterable(both),
        *chain.from_iterable(parent),
        *chain.from_iterable(votes[k].record(both) for k in LENSES),
        *omissions(c.gap, other, both[int(q.h == 5)], repeated, votes["aligned"]),
        flags(exact and bool(r[0]) for r in both),
    )
