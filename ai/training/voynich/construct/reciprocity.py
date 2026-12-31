"""Alternate tentative similarities and signed placements, keeping their provenance."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from typing import TYPE_CHECKING

from .english.constraints import column
from .similarity import Alignment, contacts, merge, partners

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Edge, Rows
    from .english.constraints import Lists

type Pairs = set[tuple[str, str]]
type Masks = dict[str, int]
type Index = dict[str, int]
ROUNDS = 5


def alternatives(model: Alignment) -> Lists:
    """Keep the original competitors and eligibility for every round."""
    result: Lists = defaultdict(set)
    for _, _, _, group in model.groups:
        words = {w for w in group if len(model.rows[0].get(w, set())) >= 2}
        for w in words:
            result[w].update(words - {w})
    return result


def encode(rows: Lists, pool: Lists, index: Index) -> Masks:
    """Give each distinct signed position a bit, shared by all alternatives."""
    masks = {}
    for w in pool:
        bits = 0
        for p in sorted(rows.get(w, set())):
            bits |= 1 << index.setdefault(p, len(index))
        masks[w] = bits
    return masks


def similarity(a: int, b: int) -> float:
    """Fraction of positions shared."""
    return (a & b).bit_count() / max(1, (a | b).bit_count())


def choices(rows: Masks, pool: Lists, *, unique: bool) -> Pairs:
    """Require two common positions. Optionally abstain on tied first choices."""
    best = {}
    for x, options in pool.items():
        a = rows[x]
        top = 0.0
        winner = ""
        tied = False
        for y in options:
            b = rows[y]
            n = (a & b).bit_count()
            if n < 2:
                continue
            score = n / (a | b).bit_count()
            if score > top:
                top, winner, tied = score, y, False
            elif score == top:
                tied = True
                winner = min(winner, y)
        if winner and not (unique and tied):
            best[x] = winner
    return {(x, y) for x, y in best.items() if x < y and best.get(y) == x}


def stability(
    model: Alignment, parts: list[Rows]
) -> list[tuple[Lists, dict[str, str]]]:
    """Keep grammar fixed and remove each internal group from the evidence in turn."""
    checks = []
    for i in range(len(parts)):
        train = [r for j, part in enumerate(parts) if i != j for r in part]
        mates = {}
        for d in (1, -1):
            mates.update(
                partners(
                    {
                        f"{d:+}{x}": row
                        for x, row in column(train, -d).items()
                        if f"{d:+}{x}" not in model.blocked
                    }
                )
            )
        checks.append((contacts(train, model.blocked), mates))
    return checks


def exchange(pairs: Pairs, counts: Counter[str]) -> Pairs:
    """Rotate partners within paired count bins. If none move, rotate globally."""
    groups: dict[tuple[int, int], list[Edge]] = defaultdict(list)
    for pair in sorted(pairs):
        x, y = sorted(pair, key=counts.__getitem__)
        groups[(counts[x].bit_length(), counts[y].bit_length())].append((x, y))

    def rotate(group: list[Edge]) -> Pairs:
        ordered = sorted(group, key=lambda p: sha256(repr(p).encode()).digest())
        return {
            (min(a, b), max(a, b))
            for (a, _), (_, b) in zip(ordered, ordered[1:] + ordered[:1], strict=True)
        }

    result = {p for group in groups.values() for p in rotate(group)}
    return rotate(sorted(pairs)) if result == pairs else result


def borrow(source: Lists, pairs: Pairs, blocked: set[str]) -> Lists:
    """Change only the origin of each cell. Do not copy a partner's whole row."""
    mates = {k: v for x, y in pairs for k, v in ((x, y), (y, x))}
    new: Lists = defaultdict(set)
    for w, row in source.items():
        for p in row:
            if p[2:] in mates:
                q = p[:2] + mates[p[2:]]
                if q not in blocked and q not in row:
                    new[w].add(q)
    return new


def edges(rows: Lists) -> Pairs:
    """Recover ordered contacts, counting the two directions just once."""
    return {
        (p[2:], w) if p[0] == "+" else (w, p[2:])
        for w, row in rows.items()
        for p in row
    }


def observed(rows: Rows) -> Pairs:
    """Collect exact ordered word contacts inside training or held boundaries."""
    return {pair for row in rows for pair in pairwise(row)}


@dataclass
class Run:
    """All training evidence used by a cycle. Examiners are separate."""

    model: Alignment
    pool: Lists
    votes: Counter[Edge]
    checks: list[tuple[Lists, dict[str, str]]]
    counts: Counter[str]
    initial: Masks
    index: Index

    @classmethod
    def learn(cls, train: Rows, parts: list[Rows]) -> Run:
        """Start from the original alignment."""
        model = Alignment.learn(train)
        pool = alternatives(model)
        index: Index = {}
        checks = stability(model, parts)
        votes: Counter[Edge] = Counter()
        for raw, mates in checks:
            votes.update(
                choices(encode(merge(raw, mates), pool, {}), pool, unique=True)
            )
        return cls(
            model,
            pool,
            votes,
            checks,
            Counter(w for r in train for w in r),
            encode(model.rows[1], pool, index),
            index,
        )

    def recheck(self, selected: Pairs, history: list[Pairs], rule: str) -> Pairs:
        """Replay only the accepted links on each reduced text, never its omitted rows."""
        for raw, mates in self.checks:
            current = {w: row.copy() for w, row in raw.items()}
            for applied in history:
                changes = borrow(
                    raw if rule == "observed" else current, applied, self.model.blocked
                )
                for w, row in changes.items():
                    current[w].update(row)
            rows = encode(merge(current, mates), self.pool, {})
            selected &= choices(rows, self.pool, unique=True)
            if not selected:
                break
        return selected

    def cycle(
        self, rule: str, level: str
    ) -> Iterator[tuple[Masks, Pairs, Pairs, Pairs]]:
        """Yield the next alignment and the chosen, applied and newly proposed pairs."""
        raw = self.model.rows[0]
        current = {w: row.copy() for w, row in raw.items()}
        masks = self.initial
        offered: Pairs = set()
        history: list[Pairs] = []
        for _ in range(ROUNDS):
            selected = choices(masks, self.pool, unique=level != "all")
            if level == "replay" and history:
                selected = self.recheck(selected, history, rule)
            elif level != "all":
                selected = {
                    p
                    for p in selected
                    if self.votes[p] >= (3 if level == "strict" else 4)
                }
            applied = (
                exchange(selected, self.counts) if rule == "shuffled" else selected
            )
            history.append(applied)
            transfers = borrow(
                raw if rule == "observed" else current, applied, self.model.blocked
            )
            for w, row in transfers.items():
                current[w].update(row)
            fresh = edges(transfers) - offered
            offered.update(fresh)
            delta = encode(merge(transfers, self.model.mates), self.pool, self.index)
            masks = {w: v | delta[w] for w, v in masks.items()}
            yield masks, selected, applied, fresh
