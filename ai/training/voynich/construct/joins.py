"""Transfer observed joins to a new partner. No held-out questions as input."""

from __future__ import annotations

from collections import Counter, defaultdict
from heapq import heappop, heappush
from typing import TYPE_CHECKING

from .data import LIMIT, cuts

if TYPE_CHECKING:
    from .data import Edge, Lists, Ranking, Text


class Top:
    """Keep a bounded list of distinct outputs by their best derivation."""

    def __init__(self, limit: int) -> None:
        """Set an output budget before inspecting candidate forms."""
        self.limit = limit
        self.live: dict[str, int] = {}
        self.heap: Ranking = []
        self.floor = 0

    def add(self, value: int, form: str) -> None:
        """Ignore stale entries when the best derivation improves."""
        if value < self.floor or value <= self.live.get(form, 0):
            return
        self.live[form] = value
        heappush(self.heap, (value, form))
        while len(self.live) > self.limit:
            score, item = heappop(self.heap)
            if self.live[item] == score:
                del self.live[item]
        if len(self.live) == self.limit:
            self.floor = self.heap[0][0]

    def ranked(self) -> Ranking:
        """Break ties by descending literal output text."""
        return sorted(((v, s) for s, v in self.live.items()), reverse=True)


class Grid:
    """Observed joins and the distinct partners on each side."""

    def __init__(self, facts: Counter[Edge]) -> None:
        """Collect the two projections without losing the observed cells."""
        self.next: dict[str, set[str]] = defaultdict(set)
        self.prev: dict[str, set[str]] = defaultdict(set)
        self.left: Counter[str] = Counter()
        self.right: Counter[str] = Counter()
        for (x, y), n in facts.items():
            self.next[x].add(y)
            self.prev[y].add(x)
            self.left[x] += n
            self.right[y] += n

    def witness(self, x: str, y: str) -> list[Edge]:
        """Return all distinct (a,b) with observed (x,b), (a,b), (a,y)."""
        return sorted(
            (a, b)
            for a in self.prev.get(y, ())
            for b in self.next[a] & self.next.get(x, set())
        )

    def counts(self, x: str) -> Counter[str]:
        """Count three-corner witnesses for every y after x in one pass."""
        shared: Counter[str] = Counter()
        for b in self.next[x]:
            shared.update(self.prev[b])
        evidence: Counter[str] = Counter()
        for a, weight in shared.items():
            if a != x:
                for y in self.next[a]:
                    evidence[y] += weight
        return evidence


def propose(text: Text, grid: Grid, *, spelling: bool, limit: int = LIMIT) -> Lists:
    """Maximize over all legal cuts, including ones yielding the same form."""
    freq, partners, exchange, gated, placed = (Top(limit) for _ in range(5))
    local = Top(limit)
    strict = Top(limit)
    rights = sorted(
        ((len(v), y, grid.right[y]) for y, v in grid.prev.items() if len(v) >= 2),
        reverse=True,
    )
    for x in sorted(grid.next, key=lambda w: (len(grid.next[w]), w), reverse=True):
        dx = len(grid.next[x])
        if dx < 2:
            break
        links = grid.counts(x)
        for dy, y, fy in rights:
            if y in grid.next[x]:
                continue
            degrees = dx * dy
            joint = links[y]
            common = grid.left[x] * fy
            if common < freq.floor and not joint:
                continue
            out = x + y if spelling else f"{x} {y}"
            if spelling and out in text.words:
                continue
            freq.add(common, out)
            if joint:
                partners.add(degrees, out)
                exchange.add(joint, out)
                if (joint >= placed.floor or degrees >= gated.floor) and (
                    text.fits_word(out) if spelling else text.fits_pair(x, y)
                ):
                    gated.add(degrees, out)
                    placed.add(joint, out)
                if (
                    spelling
                    and joint >= min(local.floor, strict.floor)
                    and text.fits_triples(out)
                ):
                    local.add(joint, out)
                    if text.fits_word(out):
                        strict.add(joint, out)
    result = {
        name: table.ranked()
        for name, table in zip(
            ("frequency", "partners", "exchange", "positions", "both"),
            (freq, partners, exchange, gated, placed),
            strict=True,
        )
    }
    if spelling:
        result.update(local=local.ranked(), strict=strict.ranked())
    return result


def inherit(
    text: Text, forms: Grid, pairs: Grid, words: Ranking, *, limit: int = LIMIT
) -> Lists:
    """Use independently attested neighbors of both parts of a proposed word."""
    popular = Top(limit)
    common = Top(limit)
    both = Top(limit)
    frequent = text.words.most_common()
    for strength, word in words[:1000]:
        for neighbor, n in frequent:
            if strength * n < popular.floor:
                break
            popular.add(strength * n, f"{word} {neighbor}")
            popular.add(strength * n, f"{neighbor} {word}")
        for x, y in cuts(word):
            if (
                min(len(forms.next.get(x, ())), len(forms.prev.get(y, ()))) < 2
                or len(forms.witness(x, y)) != strength
            ):
                continue
            beginnings = {x + b for b in forms.next[x]}
            endings = {a + y for a in forms.prev[y]}
            for forward, links in ((True, pairs.next), (False, pairs.prev)):
                left = Counter(z for w in beginnings for z in links.get(w, ()))
                right = Counter(z for w in endings for z in links.get(w, ()))
                for z in left.keys() & right.keys():
                    out = f"{word} {z}" if forward else f"{z} {word}"
                    common.add(strength * text.words[z], out)
                    both.add(strength * left[z] * right[z], out)
    return {
        "frequency": popular.ranked(),
        "shared": common.ranked(),
        "witnesses": both.ranked(),
    }


def triples(text: Text, predicted: Ranking, *, limit: int = LIMIT) -> Lists:
    """Combine edges on one common Mass, keeping the origin of each edge."""
    links: dict[str, list[tuple[str, int, int]]] = defaultdict(list)
    for (a, b), n in text.pairs.items():
        links[a].append((b, n, 0))
    for n, form in predicted:
        a, b = form.split()
        links[a].append((b, n, 1))
    tables = [[Top(limit) for _ in range(3)] for _ in range(3)]
    for a, following in links.items():
        for b, one, i in following:
            first = text.words[a] * text.words[b]
            for c, two, j in links.get(b, ()):
                if (a, b, c) in text.triples:
                    continue
                freq, overlap, outer = tables[i + j]
                whole = first * text.words[c]
                support = one * two
                if whole < freq.floor and support < min(overlap.floor, outer.floor):
                    continue
                out = f"{a} {b} {c}"
                freq.add(whole, out)
                overlap.add(support, out)
                if (a, c) in text.distance_two:
                    outer.add(support, out)
    return {
        f"{i}-{name}": t.ranked()
        for i, group in enumerate(tables)
        for name, t in zip(("frequency", "overlap", "outer"), group, strict=True)
    }
