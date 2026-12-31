"""Rebuild the tied sets and all choices independently from physical addresses."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.mutual.ledger import (
    MISSING,
    Alignment,
    Literal,
    Selection,
    trials,
)
from ai.training.prose.opening.interior.mutual.run import OUT
from ai.training.prose.opening.interior.resolve.run import DEST, pad
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import WRITTEN, Matrix, Text, mapped, numbers
from ai.training.recurrence.interior.audit import common, compare
from ai.training.recurrence.interior.report import through_end

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.opening.interior.audit import Ballot
    from ai.training.prose.opening.interior.mutual.ledger import Trial
    from ai.training.prose.opening.ledger import Tokens


def similarity(x: Tokens, y: Tokens) -> tuple[int, int, int, int]:
    """Compare consecutive positions, multiplicities and reflected words."""
    a, b = Counter(through_end(x)), Counter(through_end(y))
    mass = 6 if a == b else (a & b).total()
    rev = x[::-1] if 0 not in x else x[: x.index(0)][::-1] + x[x.index(0) :]
    left = common(x, y)
    return left, left, mass, common(rev, y)


class Both(NamedTuple):
    """Best score and the results of voting on both sides of the intersection."""

    best: int
    one: int
    edge: int
    tie: int


def direct(a: list[Literal], g: list[Alignment]) -> Selection:
    """Choose by set membership and two successive maxima on the admitted labels."""
    external = {i for i, p in enumerate(a) if p.outside != MISSING}
    table: list[dict[int, list[tuple[int, int]]]] = [
        defaultdict(list) for _ in range(4)
    ]
    for i, x in enumerate(a):
        for j, y in enumerate(g):
            for k, n in enumerate(similarity(x.words, y.words)):
                if n and (not k or i in external):
                    table[k][n].append((i, j))

    def priority(j: int) -> tuple[Tokens, int, int]:
        return g[j].score, g[j].count, -g[j].best

    top = len(a) + max(range(len(g)), key=priority)
    default = Both(0, 0, len(a), top)

    def best(k: int) -> Both:
        if not table[k]:
            return default
        n = max(table[k])
        choices = table[k][n]
        labels = {i for i, _ in choices}
        groups = {j for _, j in choices}
        first = min(labels, key=lambda i: a[i].outside) if k else min(labels)
        return Both(n, first, len(a) + min(groups), len(a) + max(groups, key=priority))

    p, q, m, r = map(best, range(4))
    u, v = (b if b.best == 6 else default for b in (p, q))
    first = min(external, key=lambda i: a[i].outside, default=0)
    return Selection(
        p.best,
        q.best,
        m.best,
        r.best,
        (
            0,
            len(a),
            top,
            first,
            v.tie,
            v.one,
            u.tie,
            u.one,
            v.edge,
            *(i for b in (q, m, r, p) for i in (b.tie, b.one, b.edge)),
        ),
    )


class Reader:
    """Join selected requests to the training paragraphs and raw occurrence index."""

    def __init__(self, split: str) -> None:
        """Read the same source with no use of the hidden words."""
        root, opening, old = directories("full")
        index = root / "links" / "index"
        self.train = Text(index)
        self.target = Text(root / "prose" / split)
        self.counts = numbers(index / "counts")
        self.positions = numbers(index / "positions")
        self.pages = numbers(root / "prose" / "train" / "pages")
        self.matrix = Matrix(opening)
        self.original = ballots(old / f"{split}.ballots")
        self.ballot = next(self.original)
        self.candidates = numbers(opening / f"{split}.ties")
        self.position = 0

    def sample(self, t: Trial) -> None:
        """Recover the original co-leader address list from earlier sorted tables."""
        number = t.menu.h.number
        while self.ballot.number < number:
            self.ballot = next(self.original)
        pos = self.position
        while self.candidates[pos] < number:
            pos += self.candidates[pos + 1] + 2
        if self.ballot.number != number or self.candidates[pos] != number:
            raise ValueError("Missing sampled training addresses")
        self.position = pos + 2 + self.candidates[pos + 1]
        self.examine(t, self.ballot, self.candidates[pos + 2 : self.position])

    def literal(self, x: Tokens, excluded: set[int], t: Trial) -> list[Literal]:
        """Use only the ending triple to locate all W, then recount the answers."""
        data = self.train.text
        key = x[-2], x[-3]
        lo, hi = self.counts[x[-1] : x[-1] + 2]

        def pair(p: int) -> tuple[int, int]:
            return data[p - 1], data[p - 2] if data[p - 1] else 0

        begin = bisect_left(self.positions, key, lo, hi, key=pair)
        end = bisect_right(self.positions, key, begin, hi, key=pair)
        groups: dict[Tokens, list[int]] = defaultdict(list)
        for at in self.positions[begin:end]:
            if tuple(data[at + 1 - len(x) : at + 1]) != x:
                continue
            words = pad(tuple(data[at + 1 : at + 7]))
            groups[words].append(at)
        n = max(map(len, groups.values()))
        if n != t.old.votes or sum(map(len, groups.values())) != t.old.sites:
            raise ValueError("Wrong literal support")
        result = []
        for text, locations in groups.items():
            if len(locations) != n:
                continue
            first = next(
                (
                    i
                    for i in locations
                    if self.pages[bisect_right(self.train.starts, i) - 1]
                    not in excluded
                ),
                MISSING,
            )
            result.append(Literal(locations[0], first, text))
        return result

    def aligned(
        self, p: Tokens, b: Ballot, ids: Sequence[int]
    ) -> tuple[list[Alignment], set[int]]:
        """Check every retained site and recompute the maximum over real displacements."""
        groups: dict[Tokens, list[int]] = defaultdict(list)
        excluded: set[int] = set()
        symbolic = tuple(range(-1, -1 - b.width, -1))
        for i in ids:
            s = self.matrix.site(i)
            groups[s.answer(self.train, symbolic, b.width)].append(i)
            excluded.add(self.pages[s.row])
        top = max(map(len, groups.values()))
        if top != b.top:
            raise ValueError("Inconsistent leading support")
        x = p[b.width + b.a : -b.z]
        aligned = []
        for positions in groups.values():
            if len(positions) != top:
                continue
            hits: dict[Tokens, list[int]] = defaultdict(list)
            for i in positions:
                site = self.matrix.site(i)
                y = tuple(self.train.row(site.row, site.cut)[site.width + b.a : -b.z])
                hits[compare(x, y)].append(i)
            best = max(hits)
            words = pad(self.matrix.site(positions[0]).answer(self.train, p, b.width))
            aligned.append(
                Alignment(positions[0], best, hits[best][0], len(hits[best]), words)
            )
        return aligned, excluded

    def examine(self, t: Trial, b: Ballot, ids: Sequence[int]) -> None:
        """Demand identical training addresses, sets, labels and scores."""
        menu = t.menu
        h = menu.h
        p = tuple(self.target.row(h.row, h.cut))
        g, excluded = self.aligned(p, b, ids)
        a = self.literal(p[-h.width :], excluded, t)
        if (
            a != [menu.literal(i) for i in range(h.a)]
            or sum(x.outside != MISSING for x in a) != h.d
        ):
            raise ValueError(
                (h.number, "Literal contributors or outside support differ")
            )
        if g != [menu.alignment(i) for i in range(h.g)]:
            raise ValueError((h.number, "Alignment contributors differ"))
        if direct(a, g) != t.choices:
            raise ValueError((h.number, "Different answers"))


def check(split: str) -> None:
    """Validate every sparse change and replay a sample with and without agreement."""
    prior = WRITTEN.iter_unpack(mapped(DEST / f"{split}.both_tie"))
    now = WRITTEN.iter_unpack(mapped(OUT / f"{split}.common"))
    choices = trials(split)
    t = next(choices, None)
    r = Reader(split)
    n = checked = seen = 0
    extra: Counter[int] = Counter()
    for x, y in zip(prior, now, strict=True):
        seen += 1
        if not t or x[0] != t.menu.h.number:
            if x != y:
                raise ValueError("Change outside both ties")
            continue
        menu = t.menu
        replies = t.spellings()
        if x[1:] != replies["tie"] or y != (x[0], *replies["common"]):
            raise ValueError("Wrong materialization of common")
        category = t.choices.outside
        if category == 6:
            if not any(
                menu.literal(i).outside != MISSING and menu.words(i) == y[1:]
                for i in range(menu.h.a)
            ):
                raise ValueError("Missing outside supporter")
        elif x != y:
            raise ValueError("Change without exact agreement")
        if n % 503 == 0 or extra[category] < 24:
            r.sample(t)
            checked += 1
            extra[category] += 1
        t = next(choices, None)
        n += 1
    if t is not None:
        raise ValueError("Missing double ties")
    print(
        split,
        seen,
        "overrides",
        n,
        "double ties",
        checked,
        "directly verified",
        checked * 21,
        "votes",
    )
    print("checked by K", *(extra[k] for k in range(7)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    check(parser.parse_args().split)
