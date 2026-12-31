"""Independent paragraph comparison by spelling, order and one-to-one support."""

from __future__ import annotations

import hashlib
import operator
from collections import defaultdict
from functools import cache, lru_cache
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Hashable, Iterator

type Paragraph = tuple[str, ...]
type Article = list[Paragraph]
type Location = tuple[int, int]
type Starts = tuple[Location, ...]
type Grid = dict[int, dict[int, int]]


@lru_cache(maxsize=50000)
def withheld(spelling: str) -> bool:
    """Hide a whole case-folded family in both articles at once."""
    return (
        hashlib.sha256(("revisions/mask/" + spelling.casefold()).encode()).digest()[0]
        % 8
        == 0
    )


def placements(article: Article, width: int) -> Iterator[tuple[Paragraph, Location]]:
    """Give every starting position, without crossing a paragraph boundary."""
    for i, row in enumerate(article):
        for k in range(len(row) - width + 1):
            yield row[k : k + width], (i, k)


def singles[T: Hashable](items: Iterator[tuple[T, Location]]) -> dict[T, Location]:
    """Exclude all repeated keys, even those repeated in the same paragraph."""
    seen: dict[T, Location] = {}
    multi: set[T] = set()
    for key, location in items:
        if key in seen:
            multi.add(key)
        else:
            seen[key] = location
    for key in multi:
        del seen[key]
    return seen


def common(
    x: Article, y: Article, width: int, *, masked: bool | None
) -> Iterator[tuple[Paragraph, Location, Location]]:
    """Find unique literal Collections, optionally requiring a particular mask state."""
    left = singles(placements(x, width))
    right = singles(placements(y, width))
    for key, old in left.items():
        if key in right and (masked is None or masked == any(map(withheld, key))):
            yield key, old, right[key]


def ordered(matches: Starts) -> int:
    """Check every possible preceding disjoint triple directly, preserving order."""
    lengths: list[int] = []
    for k, (a, b) in enumerate(matches):
        best = 0
        for j in range(k):
            if matches[j][0] + 3 <= a and matches[j][1] + 3 <= b:
                best = max(best, lengths[j])
        lengths.append(1 + best)
    return max(lengths, default=0)


def packed(starts: list[int]) -> int:
    """Count the maximum number disjoint on one axis using equal-length intervals."""
    stop = n = 0
    for spot in sorted(starts):
        if spot >= stop:
            n += 1
            stop = spot + 3
    return n


def greedy(matches: Starts) -> int:
    """Return a lower bound from any given order, checking both axes jointly."""
    occupied = (set[int](), set[int]())
    n = 0
    for a, b in matches:
        u = range(a, a + 3)
        v = range(b, b + 3)
        if occupied[0].isdisjoint(u) and occupied[1].isdisjoint(v):
            occupied[0].update(u)
            occupied[1].update(v)
            n += 1
    return n


def conflicts(matches: Starts) -> list[int]:
    """Encode exactly those choices that would reuse a token on either side."""
    joined = [1 << i for i in range(len(matches))]
    for axis in (0, 1):
        lists: dict[int, int] = {}
        for i, pair in enumerate(matches):
            for k in range(pair[axis], pair[axis] + 3):
                previous = lists.get(k, 0)
                joined[i] |= previous
                lists[k] = previous | (1 << i)
                while previous:
                    bit = previous & -previous
                    joined[bit.bit_length() - 1] |= 1 << i
                    previous ^= bit
    return joined


def search(matches: Starts) -> int:
    """Check the exact disjoint count when simple bounds on it differ."""
    hits = conflicts(matches)

    @cache
    def best(mask: int) -> int:
        if not mask:
            return 0
        # Split into independent components before making either choice.
        unseen = mask
        component = 0
        frontier = mask & -mask
        while frontier:
            bit = frontier & -frontier
            component |= bit
            unseen ^= bit
            frontier = (frontier ^ bit) | (hits[bit.bit_length() - 1] & unseen)
        if unseen:
            return best(unseen) + best(component)
        members = [i for i in range(len(matches)) if mask & (1 << i)]
        at = tuple(matches[i] for i in members)
        bound = min(packed([x for x, _ in at]), packed([y for _, y in at]))
        if greedy(at) == bound:
            return bound
        i = max(members, key=lambda k: (hits[k] & mask).bit_count())
        include = 1 + best(mask & ~hits[i])
        if include == bound:
            return bound
        return max(include, best(mask ^ (1 << i)))

    value = best((1 << len(matches)) - 1)
    best.cache_clear()
    return value


def unordered(matches: Starts, monotone: int) -> int:
    """Retain both disjointness requirements but permit any permutation."""
    bound = min(packed([x for x, _ in matches]), packed([y for _, y in matches]))
    if bound == monotone:
        return bound
    other = tuple(sorted(matches, key=operator.itemgetter(1)))
    for order in (matches, matches[::-1], other, other[::-1]):
        if greedy(order) == bound:
            return bound
    return search(matches)


class Pick(NamedTuple):
    """Strongest and second strongest support. The first paragraph wins ties."""

    row: int
    count: int
    rival: int


def choose(options: dict[int, int]) -> Pick:
    """Resolve ties by earliest row and preserve the equal count."""
    ordered_options = sorted(((-n, k) for k, n in options.items()))
    if not ordered_options:
        return Pick(-1, 0, 0)
    least, row = ordered_options[0]
    return Pick(row, -least, -ordered_options[1][0] if len(ordered_options) > 1 else 0)


class Record(NamedTuple):
    """A second derivation of one line in the evidence ledger."""

    old: int
    new: int
    x: int
    y: int
    count: int
    rival_x: int
    rival_y: int


class Support:
    """Count rivals in both directions with no conditioning on subsequent retention."""

    def __init__(self, x: Article, y: Article, votes: Grid) -> None:
        """Construct the transpose explicitly."""
        self.x = x
        self.y = y
        self.forward = {i: choose(v) for i, v in votes.items()}
        reverse: Grid = defaultdict(dict)
        for i, row in votes.items():
            for j, n in row.items():
                reverse[j][i] = n
        self.reverse = {j: choose(v) for j, v in reverse.items()}

    def pick(self, i: int) -> Pick:
        """Read the strongest positive proposal or an explicit abstention."""
        return self.forward.get(i, Pick(-1, 0, 0))

    def assess(self, i: int) -> str:
        """Account separately for each cause of rejection."""
        j, n, rival = self.pick(i)
        if j < 0:
            return "none"
        if n < 3:
            return "few"
        if 3 * n * 5 < 3 * max(len(self.x[i]), len(self.y[j])):
            return "sparse"
        if n - rival < 2:
            return "margin"
        k, m, other = self.reverse[j]
        if k != i or m - other < 2:
            return "reciprocal"
        return "retained"

    def records(self, old: int, new: int) -> Iterator[Record]:
        """Recreate every retained coordinate including its two rival counts."""
        for i in range(len(self.x)):
            if self.assess(i) == "retained":
                j, n, rival = self.pick(i)
                yield Record(
                    old + i,
                    new + j,
                    len(self.x[i]),
                    len(self.y[j]),
                    n,
                    rival,
                    self.reverse[j].rival,
                )


def collections(x: Article, y: Article, *, hide: bool) -> dict[str, Support]:
    """Count ordered triples, and when masking also try unordered triples and words."""
    positions: dict[Location, list[Location]] = defaultdict(list)
    for _, (i, a), (j, b) in common(x, y, 3, masked=False if hide else None):
        positions[(i, j)].append((a, b))
    order: Grid = defaultdict(dict)
    free: Grid = defaultdict(dict)
    for (i, j), at in positions.items():
        sites = tuple(sorted(at))
        order[i][j] = ordered(sites)
        if hide:
            free[i][j] = unordered(sites, order[i][j])
    result = {"ordered": Support(x, y, order)}
    if hide:
        words: Grid = defaultdict(dict)
        for _, (i, _), (j, _) in common(x, y, 1, masked=False):
            words[i][j] = words[i].get(j, 0) + 1
        result["free"] = Support(x, y, free)
        result["words"] = Support(x, y, words)
    return result
