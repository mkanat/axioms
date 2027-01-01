"""Infer reciprocal choices from the two sides of individual occurrences."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.voynich.construct.data import Edge, Rows

type Frames = dict[str, set[Edge]]
type Links = dict[str, str]
type Scores = dict[Edge, float]


def counts(rows: Rows) -> Counter[str]:
    """Count token occurrences including edges."""
    return Counter(x for row in rows for x in row)


def frames(rows: Rows, words: set[str]) -> Frames:
    """Keep ordered, jointly witnessed neighbors. Duplicates give no extra credit."""
    groups: Frames = {x: set() for x in words}
    for row in rows:
        for left, x, right in zip(row, row[1:], row[2:], strict=False):
            if x in groups and left != right:
                groups[x].add((left, right))
    return groups


def varies(matches: set[Edge]) -> bool:
    """Require diversity on each side."""
    if len(matches) < 2:
        return False
    left, right = next(iter(matches))
    return any(x != left for x, _ in matches) and any(r != right for _, r in matches)


class Match(NamedTuple):
    """Number of extra one- and two-anchor matches, with confidence check."""

    one: int
    two: int
    supported: bool


def align(a: set[Edge], b: set[Edge], common: set[Edge], links: Links) -> Match:
    """Match remaining frames once each, preferring a single change.

    Each orbit lies in a 2 x 2 square. Its one-change graph is complete
    between parities of corners. Any maximal one-change matching therefore
    has maximum size, and any remaining opposing corners can match diagonally.
    """
    used_a: set[Edge] = set()
    used_b: set[Edge] = set()
    for left, right in sorted(a - common):
        options = ((links.get(left, left), right), (left, links.get(right, right)))
        for target in options:
            if target in b and target not in common and target not in used_b:
                used_a.add((left, right))
                used_b.add(target)
                break
    one = len(used_a)
    for left, right in a - common - used_a:
        if left in links and right in links and links[left] != right:
            target = links[left], links[right]
            if target in b and target not in common and target not in used_b:
                used_a.add((left, right))
                used_b.add(target)
    return Match(
        one, len(used_a) - one, varies(common | used_a) and varies(common | used_b)
    )


@dataclass
class Comparison:
    """Placement scores with and without borrowing between paired origins."""

    literal: Scores
    full: Scores
    single: Scores
    supported: set[Edge]
    extra: Counter[str]


def variants(row: set[Edge], links: Links) -> set[Edge]:
    """Index reachable frames so matching can skip unrelated occurrences."""
    result: set[Edge] = set()
    for x, y in row:
        if x in links:
            result.add((links[x], y))
        if y in links:
            result.add((x, links[y]))
        if x in links and y in links and links[x] != y:
            result.add((links[x], links[y]))
    return result


def compare(groups: Frames, links: Links) -> Comparison:
    """Compute all candidate scores; the smaller row suffices to find matches."""
    literal: Scores = {}
    full: Scores = {}
    single: Scores = {}
    supported: set[Edge] = set()
    extra: Counter[str] = Counter()
    movable: Frames = {}
    if links:
        movable = {
            x: {p for p in row if p[0] in links or p[1] in links}
            for x, row in groups.items()
        }
    reachable = {x: variants(row, links) for x, row in movable.items()}
    for pair in combinations(sorted(groups), 2):
        x, y = pair
        a, b = groups[x], groups[y]
        common = a & b
        size = len(a) + len(b)
        n = len(common)
        literal[pair] = n / (size - n) if n else 0.0
        full[pair] = literal[pair]
        single[pair] = literal[pair]
        if links and movable[x] and movable[y]:
            if len(movable[x]) > len(movable[y]):
                x, y = y, x
            more = align(movable[x] & reachable[y], movable[y], common, links)
            if more.one or more.two:
                extra["pairs"] += 1
                extra["one"] += more.one
                extra["two"] += more.two
                n += more.one
                single[pair] = n / (size - n)
                n += more.two
                full[pair] = n / (size - n)
            if more.supported:
                supported.add(pair)
        elif varies(common):
            supported.add(pair)
    return Comparison(literal, full, single, supported, extra)


def mutual(scores: Scores, supported: set[Edge]) -> set[Edge]:
    """Select positive, strictly mutual first choices before checking support."""
    best: ScoresByWord = {}
    for (x, y), score in scores.items():
        if not score:
            continue
        for a, b in ((x, y), (y, x)):
            old = best.get(a)
            if old is None or old[0] < score:
                best[a] = (score, b)
            elif old[0] == score:
                best[a] = (score, None)
    return {(x, y) for x, y in supported if best[x][1] == y and best[y][1] == x}


type ScoresByWord = dict[str, tuple[float, str | None]]


def paired(pairs: set[Edge]) -> Links:
    """Materialize both directions of disjoint links."""
    result: Links = {}
    for x, y in sorted(pairs):
        if x in result or y in result or x == y:
            raise ValueError("Links must be disjoint")
        result[x], result[y] = y, x
    return result


def exchange(links: Links, frequency: Counter[str]) -> Links:
    """Rotate the less frequent endpoints in count order."""
    ordered = sorted(
        (frequency[x], x, y)
        for x, y in links.items()
        if (frequency[x], x) < (frequency[y], y)
    )
    return paired(
        {
            (x, y)
            for (_, x, _), (_, _, y) in zip(
                ordered, ordered[1:] + ordered[:1], strict=True
            )
        }
    )


@dataclass
class Stage:
    """The fixed inventory and two independent parts of one text."""

    frequency: Counter[str]
    groups: Frames
    halves: tuple[Rows, Rows]

    @classmethod
    def build(cls, halves: tuple[Rows, Rows], excluded: set[str]) -> Stage:
        """Choose the most frequent eligible centers in the pooled observations."""
        rows = halves[0] + halves[1]
        freq = counts(rows)
        pool = frames(
            rows, {x for x, n in freq.items() if n >= 4 and x not in excluded}
        )
        words = sorted(
            (x for x, row in pool.items() if len(row) >= 4), key=lambda x: (-freq[x], x)
        )
        return cls(freq, {x: pool[x] for x in words[:512]}, halves)

    def qualify(self, links: Links) -> tuple[Links, tuple[int, ...]]:
        """Require complete agreement on the union and both parts."""
        pooled = compare(self.groups, links)
        selected = mutual(pooled.full, pooled.supported)
        sizes = [len(selected)]
        for rows in self.halves:
            part = compare(frames(rows, set(self.groups)), links)
            found = mutual(part.full, part.supported)
            sizes.append(len(found))
            selected &= found
        return paired(selected), tuple(sizes)
