"""Reconstruct the competing whole continuations using only one visible prompt."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.engine import Decision, short
from ai.training.prose.opening.interior.mutual.ledger import MISSING, Alignment, Literal
from ai.training.prose.opening.interior.resolve.run import pad
from ai.training.prose.opening.ledger import FRAME, Matrix, Text, numbers
from ai.training.recurrence.interior.audit import common

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.prose.live.engine import Evidence
    from ai.training.prose.live.names import Words


class Frame(NamedTuple):
    """Primary opening choice, site address and visible anchors from the live query."""

    active: int
    extent: int
    width: int
    left: int
    right: int
    step: int
    support: int
    tied: int
    origin: int
    donor_width: int
    words: Words

    @classmethod
    def parse(cls, line: str) -> Frame | None:
        """Decode the opening program's primary choice, ignoring column controls."""
        fields = tuple(map(int, line.split()))
        if fields == (0,):
            return None
        if len(fields) != 28:
            raise ValueError("Malformed opening response")
        return cls(*fields[:10], fields[10:16])

    def ordinary(self) -> Decision:
        """Return the original alignment with its physical training source."""
        reason = f"L={self.extent}, X width={self.width}, B={self.left}, C={self.right}, votes={self.support}, tie={bool(self.tied)}"
        return Decision(short(self.words), "edge", self.origin, reason)


class Residual(NamedTuple):
    """Retained sites and both protected reaches, with X already removed."""

    ids: list[int]
    a: int
    z: int

    def inside(self, p: Words) -> Words:
        """Trim both reaches from either side of the comparison."""
        return p[self.a : -self.z]


def placements(x: Words, y: Words) -> Counter[int]:
    """Count all signed displacements, including disjoint matching positions."""
    rows: dict[int, list[int]] = defaultdict(list)
    for j, v in enumerate(y):
        rows[v].append(j)
    return Counter(j - i for i, v in enumerate(x) for j in rows.get(v, ()))


def rank(x: Words, y: Words) -> Words:
    """Prioritize the strongest agreement, then the two old origins."""
    m = placements(x, y)
    a, b = m[0], m[len(y) - len(x)]
    return max(m.values(), default=0), max(a, b), min(a, b)


def best(proposals: Sequence[Alignment]) -> Alignment:
    """Resolve by the number of supporters at the strongest rank, then earliest."""
    return max(proposals, key=lambda g: (g.score, g.count, -g.best))


class Training:
    """Hold the persistent read-only training evidence across prompts."""

    def __init__(self, base: Path) -> None:
        """Open only the original training rows, sites and occurrence tables."""
        root = base / "links" / "index"
        self.train = Text(root)
        self.pages = numbers(base / "prose" / "train" / "pages")
        self.matrix = Matrix(base / "prose" / "opening")
        self.posts = numbers(root / "positions")
        self.counts = numbers(root / "counts")

    @cached_property
    def frames(self) -> dict[Words, range]:
        """Index strict frames lazily, only when an earlier answer is contested."""
        return {
            row[:5]: range(row[6], row[6] + row[7])
            for row in FRAME.iter_unpack(self.matrix.frames)
            if not row[5]
        }

    def middle(self, index: int) -> Words:
        """Locate the middle of a training opening before its suggested words."""
        s = self.matrix.site(index)
        return tuple(self.train.row(s.row, s.cut)[s.width :])

    def origin(self, index: int) -> int:
        """Translate the opening index to the last visible training position."""
        s = self.matrix.site(index)
        return self.train.starts[s.row] + s.cut - 1

    def retained(self, e: Evidence, f: Frame) -> Residual:
        """Repeat the edge search and include every tied site in the winning pool."""
        p = e.prompt[f.width :]
        group = self.frames[(*p[:2], *p[-3:])]
        a, z = f.left, max(e.one.width, f.right)
        ids = []
        for i in group:
            site = self.matrix.site(i)
            if site.tier or site.cut - site.width < f.left + f.right:
                continue
            y = tuple(self.train.row(site.row, site.cut)[site.width :])
            if p[: f.left] != y[: f.left] or p[-f.right :] != y[-f.right :]:
                continue
            n = min(len(p), len(y))
            left = min(common(p, y), n - f.right)
            right = min(common(p[::-1], y[::-1]), n - f.left)
            length = min(n, left + right)
            if length > f.extent:
                raise ValueError("A longer alignment was missed")
            if length == f.extent:
                ids.append(i)
                a, z = max(a, left), max(z, right)
        if not ids:
            raise ValueError("No supporting alignment")
        return Residual(ids, a, z)

    def aligned(self, e: Evidence, f: Frame, r: Residual) -> list[Alignment]:
        """Vote by position symbols and reconstruct each strongest supporting site."""
        symbols = tuple(range(-1, -1 - f.width, -1))
        groups: dict[Words, list[int]] = defaultdict(list)
        for i in r.ids:
            site = self.matrix.site(i)
            groups[site.answer(self.train, symbols, f.width)].append(i)
        x = r.inside(e.prompt[f.width :])
        top = max(map(len, groups.values()))
        result = []
        for ids in groups.values():
            if len(ids) != top:
                continue
            counts: dict[Words, list[int]] = defaultdict(list)
            for i in ids:
                counts[rank(x, r.inside(self.middle(i)))].append(i)
            z = max(counts)
            raw = self.matrix.site(ids[0]).answer(self.train, e.prompt, f.width)
            result.append(Alignment(ids[0], z, counts[z][0], len(counts[z]), pad(raw)))
        if (
            len(result) < 2
            or f.support != top
            or self.origin(result[0].first) != f.origin
            or result[0].words != f.words
        ):
            raise ValueError("Opening ballots disagree")
        return result

    def locate(self, w: Words) -> tuple[int, int, int]:
        """Use the least populated triple, checking exact membership afterwards."""
        data = self.train.text

        def prior(i: int) -> tuple[int, int]:
            return data[i - 1], data[i - 2] if data[i - 1] else 0

        def positions(j: int) -> tuple[int, int, int]:
            lo, hi = self.counts[w[j] : w[j] + 2]
            pair = w[j - 1], w[j - 2]
            a = bisect_left(self.posts, pair, lo, hi, key=prior)
            z = bisect_right(self.posts, pair, a, hi, key=prior)
            return a, z, j

        return min((positions(j) for j in range(2, len(w))), key=lambda t: t[1] - t[0])

    def exact(self, e: Evidence) -> Words:
        """Use the complete compact list or recount W with no location cap."""
        if e.witnesses:
            return e.witnesses
        w = e.prompt[-e.one.width :]
        lo, hi, j = self.locate(w)
        return tuple(
            i - j + len(w) - 1
            for i in self.posts[lo:hi]
            if i >= j and tuple(self.train.text[i - j : i - j + len(w)]) == w
        )

    def literals(self, e: Evidence, r: Residual) -> list[Literal]:
        """Require a complete leading reply and mark independent training articles."""
        excluded = {self.pages[self.matrix.site(i).row] for i in r.ids}
        groups: dict[Words, list[int]] = defaultdict(list)
        locations = self.exact(e)
        for i in locations:
            groups[pad(tuple(self.train.text[i + 1 : i + 7]))].append(i)
        top = max(map(len, groups.values()))
        result = []
        for words, ids in groups.items():
            if len(ids) == top:
                at = next(
                    (
                        i
                        for i in ids
                        if self.pages[bisect_right(self.train.starts, i) - 1]
                        not in excluded
                    ),
                    MISSING,
                )
                result.append(Literal(ids[0], at, words))
        if (
            len(locations) != e.one.sites
            or len(result) < 2
            or top != e.one.votes
            or result[0].first != e.one.whole
        ):
            raise ValueError("Literal ballots disagree")
        return result
