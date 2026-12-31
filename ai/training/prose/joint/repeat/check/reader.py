"""Reconstruct shared, loose and additional sites at the same width."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.gap.check.replay import (
    LIMIT,
    LONGEST,
    Site,
    decide,
)

if TYPE_CHECKING:
    from ai.training.prose.joint.gap.check.replay import Decision, Words
    from ai.training.prose.joint.recur.check.reader import Archive


class Window(NamedTuple):
    """Second X distance, minimum width, cheapest cost and possible endings."""

    nearest: int
    minimum: int
    visits: int
    ends: tuple[int, ...]


class Group(NamedTuple):
    """All addresses passing the two definitions at the shared width."""

    length: int
    bound: tuple[int, ...]
    loose: tuple[int, ...]
    other: tuple[int, ...]


NONE = Group(0, (), (), ())


class Result(NamedTuple):
    """The fields expected in the C++ alignment record."""

    nearest: int
    minimum: int
    visits: int
    length: int
    repeats: int
    pages: int
    varied: int
    bound: Decision
    loose: Decision
    other: Decision

    def fields(self) -> Words:
        """Serialize the three decisions after the search dimensions."""
        return (*self[:7], *self.bound, *self.loose, *self.other)


def project(source: Archive, q: Words, w: int) -> Window:
    """Enumerate fixed intervals at each width and intersect their projections."""
    x = q[-1]
    last = min(len(q), LONGEST)
    prior = next((j for j in range(2, last + 1) if q[-j] == x), 0)
    if prior:
        for width in range(prior, last + 1):
            part = q[-width:]
            if width - part.count(x) <= max(1, w):
                continue
            possible = [
                (width - j, source.occurrences(part[i:j]))
                for i in range(width)
                for j in range(i + 1, min(i + 3, width) + 1)
                if x not in part[i:j]
            ]
            cost = min(len(posts) for _, posts in possible)
            if cost > LIMIT:
                continue
            ends: set[int] | None = None
            for shift, posts in possible:
                if len(posts) <= LIMIT:
                    pool = {
                        p + shift for p in posts if p + shift + 1 < len(source.text)
                    }
                    ends = pool if ends is None else ends.intersection(pool)
                    if not ends:
                        break
            return Window(prior, width, cost, tuple(sorted(ends or ())))
    return Window(prior, 0, 0, ())


def bound_length(source: Archive, q: Words, minimum: int, p: int) -> int:
    """Require exact equality after replacing every X in the whole ending."""
    x, y = q[-1], source.text[p]
    if not y or y == x:
        return 0
    best = 0
    for width in range(minimum, min(len(q), p - 1) + 1):
        part = q[-width:]
        changed = tuple(y if t == x else t for t in part)
        if y in part or changed != tuple(source.text[p + 1 - width : p + 1]):
            break
        best = width
    return best


def loose(source: Archive, part: Words, p: int) -> bool:
    """Allow any non-X spelling at the earlier occurrences of X."""
    x, y = part[-1], source.text[p]
    if p <= len(part) or not y or y in part:
        return False
    actual = source.text[p + 1 - len(part) : p + 1]
    return all(
        a == b if a != x else b not in {0, x} for a, b in zip(part, actual, strict=True)
    )


def groups(source: Archive, q: Words, selected: Window) -> Group:
    """Determine the maximal tied width first, then compare the looser rule."""
    stored = {p: bound_length(source, q, selected.minimum, p) for p in selected.ends}
    width = max(stored.values(), default=0)
    if not width:
        return NONE
    tied = {p for p in stored if stored[p] == width}
    wider = {p for p in stored if loose(source, q[-width:], p)}
    if not tied <= wider:
        raise ValueError("Missing shared donor from the loose comparison")
    return Group(
        width,
        tuple(sorted(tied)),
        tuple(sorted(wider)),
        tuple(sorted(wider - tied)),
    )


def across(source: Archive, sites: tuple[int, ...]) -> tuple[int, int]:
    """Test explicit pairs from different articles with different Y spellings."""
    pairs = {(source.page(p), source.text[p]) for p in sites}
    multiple = len({a for a, _ in pairs}) > 1
    varied = len({b for _, b in pairs}) > 1
    support = any(a != b and y != z for (a, y), (b, z) in combinations(pairs, 2))
    if support != (multiple and varied):
        raise ValueError("No literal pair confirming joint support")
    return int(multiple), int(varied)


def decide_group(source: Archive, q: Words, w: int) -> Result:
    """Recompute all aggregate facts and ballots from the physical sites."""
    selected = project(source, q, w)
    match = groups(source, q, selected)
    pages, varied = across(source, match.bound)
    repeats = q[-match.length :].count(q[-1]) if match.length else 0

    def ballot(sites: tuple[int, ...]) -> Decision:
        return decide(source, [Site(p, match.length, 1) for p in sites])

    return Result(
        selected.nearest,
        selected.minimum,
        selected.visits,
        match.length,
        repeats,
        pages,
        varied,
        ballot(match.bound),
        ballot(match.loose),
        ballot(match.other),
    )
