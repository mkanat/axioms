"""Project earlier edits relative to the Masses around each later occurrence."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.exchange import (
    DEPTH,
    Shared,
    changes,
    columns,
    places,
    shared,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.revisions.reuse.exchange import (
        Columns,
        Passage,
        Words,
    )


class Contrast(NamedTuple):
    """Signed support and controlled losses of the same positional information."""

    same: int
    left: int
    adjacent: int
    near: int
    reflected: int
    rotated: int
    unsigned: int
    anywhere: int

    def minus(self, other: Contrast) -> Contrast:
        """Count Y support minus X support with exactly the same observations."""
        return Contrast(*(a - b for a, b in zip(self, other, strict=True)))


class Matrix:
    """M(neighbor, Collection) from a growing collection of paragraphs."""

    def __init__(self, x: Words) -> None:
        """Keep the positions on either side distinct even when a neighbor recurs."""
        self.x = x
        self.left: list[set[str]] = [set() for _ in range(DEPTH)]
        self.right: list[set[str]] = [set() for _ in range(DEPTH)]
        self.count = 0
        self.any: set[str] = set()

    def observe(self, row: Words) -> None:
        """Count each use. For each neighbor store every observed position."""
        for i in places(row, self.x):
            left, right = columns(row, i, len(self.x))
            for j, t in enumerate(left):
                self.left[j].add(t)
            for j, t in enumerate(right):
                self.right[j].add(t)
            self.any.update(left, right)
            self.count += 1

    def support(self, given: Columns) -> int:
        """Count satisfied signed positions, including Start and End."""
        left, right = given
        return sum(t in self.left[k] for k, t in enumerate(left)) + sum(
            t in self.right[k] for k, t in enumerate(right)
        )

    def scores(self, given: Columns) -> Contrast:
        """Compare the same observed positions while changing the origin conventions."""
        same = adjacent = near = reflected = rotated = unsigned = anywhere = left = 0
        for query, side, opposite in (
            (given.left, self.left, self.right),
            (given.right, self.right, self.left),
        ):
            for i, t in enumerate(query):
                direct = t in side[i]
                opposite_use = t in opposite[i]
                same += direct
                left += direct and side is self.left
                adjacent += direct and i == 0
                near += direct and i < 2
                reflected += opposite_use
                rotated += t in side[(i + 1) % DEPTH]
                unsigned += direct or opposite_use
                anywhere += t in self.any
        return Contrast(
            same, left, adjacent, near, reflected, rotated, unsigned, anywhere
        )


class Memories:
    """Prior paragraphs, indexed by Mass only when a word has actually changed."""

    def __init__(self) -> None:
        """Maintain one position table per X or Y within one page."""
        self.rows: list[Words] = []
        self.observed: dict[Words, Matrix] = {}

    def add(self, row: Words) -> None:
        """Make a revealed row available to future comparisons."""
        self.rows.append(row)
        for table in self.observed.values():
            table.observe(row)

    def lookup(self, x: Words) -> Matrix:
        """Include use before the first change, even if it happened much earlier."""
        if x not in self.observed:
            matrix = Matrix(x)
            for row in self.rows:
                matrix.observe(row)
            self.observed[x] = matrix
        return self.observed[x]


class Witness(NamedTuple):
    """A visible change in an earlier pair of paragraphs."""

    row: int
    i: int
    j: int
    y: Words
    common: Columns


class Offer(NamedTuple):
    """Evidence for X changing to Y at this particular position."""

    i: int
    x: Words
    y: Words
    first: Words
    latest: Words
    old_x: int
    new_x: int
    old_y: int
    new_y: int
    votes: int
    outcomes: int
    observed: int
    opposed: int
    best: Shared
    donor: int
    donor_i: int
    donor_j: int
    contrast: Contrast

    @property
    def stop(self) -> int:
        """Exclusive end in the paragraph still to be written."""
        return self.i + len(self.x)

    @property
    def exclusive(self) -> bool:
        """The new version never used X, and the old one never used Y."""
        return self.new_x == self.old_y == 0

    @property
    def unanimous(self) -> bool:
        """Every earlier use of X changed to Y, every new Y has an old X."""
        return self.votes == self.old_x == self.new_y and self.exclusive


class Origin(NamedTuple):
    """A single proposed exchange and all the locations that nominated it."""

    x: Words
    direct: list[Witness]
    old_x: Matrix
    new_x: Matrix
    old_y: Matrix
    new_y: Matrix
    first: Words
    latest: Words
    outcomes: int

    def offer(self, given: Columns, i: int) -> Offer:
        """Take the strongest positional witness for each comparison separately."""
        matches = [shared(given, w.common) for w in self.direct]
        k = max(range(len(matches)), key=lambda j: matches[j].same)
        source = self.direct[k]
        top = Shared(
            matches[k].same,
            matches[k].left,
            max(s.near for s in matches),
            max(s.touch for s in matches),
            max(s.flipped for s in matches),
            max(s.shifted for s in matches),
            max(s.anywhere for s in matches),
            max(s.unsigned for s in matches),
        )
        before, after = self.new_x.scores(given), self.new_y.scores(given)
        return Offer(
            i,
            self.x,
            source.y,
            self.first,
            self.latest,
            self.old_x.count,
            self.new_x.count,
            self.old_y.count,
            self.new_y.count,
            len(matches),
            self.outcomes,
            after.same,
            before.same,
            top,
            source.row,
            source.i,
            source.j,
            after.minus(before),
        )


class History:
    """The writer sees only earlier paired rows and the old paragraph to revise."""

    def __init__(self) -> None:
        """Begin each article with empty memories."""
        self.old = Memories()
        self.new = Memories()
        self.support: dict[Words, list[Witness]] = defaultdict(list)
        self.index: dict[str, list[Words]] = defaultdict(list)
        self.cache: dict[Words, Origin] = {}

    def learn(self, passage: Passage) -> None:
        """Align earlier changes by exact Mass, retaining the surrounding positions."""
        row = len(self.old.rows)
        self.old.add(passage.old)
        self.new.add(passage.new)
        for d in changes(passage):
            if d.x not in self.support:
                before = self.index[d.x[0]]
                before.append(d.x)
                before.sort(key=len, reverse=True)
            self.cache.pop(d.x, None)
            c = columns(passage.old, d.i, len(d.x)).same(
                columns(passage.new, d.j, len(d.y))
            )
            self.support[d.x].append(Witness(row, d.i, d.j, d.y, c))

    def origin(self, x: Words) -> Origin:
        """Find the most frequently proposed Y, resolving ties by earliest use."""
        if x not in self.cache:
            witnesses = self.support[x]
            votes = Counter(w.y for w in witnesses)
            y = votes.most_common(1)[0][0]
            self.cache[x] = Origin(
                x,
                [w for w in witnesses if w.y == y],
                self.old.lookup(x),
                self.new.lookup(x),
                self.old.lookup(y),
                self.new.lookup(y),
                witnesses[0].y,
                witnesses[-1].y,
                len(votes),
            )
        return self.cache[x]

    def offers(self, old: Words) -> Iterator[Offer]:
        """Visit nonoverlapping places from the left. Prefer longer Collections."""
        if not self.index:
            return
        stop = 0
        for i, word in enumerate(old):
            if i < stop or word not in self.index:
                continue
            for x in self.index[word]:
                if old[i : i + len(x)] == x:
                    yield self.origin(x).offer(columns(old, i, len(x)), i)
                    stop = i + len(x)
                    break


def rewrite(row: Words, offers: Sequence[Offer], choices: Iterable[Words]) -> Words:
    """Simultaneously change the specified intervals, allowing unequal lengths."""
    new: list[str] = []
    start = 0
    for offer, y in zip(offers, choices, strict=True):
        if offer.i < start or row[offer.i : offer.stop] != offer.x:
            raise ValueError("Offer outside its original position")
        new.extend(row[start : offer.i])
        new.extend(y)
        start = offer.stop
    new.extend(row[start:])
    return tuple(new)
