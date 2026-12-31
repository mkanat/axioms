"""Enumerate possible replacements independently using joined paired rows."""

from __future__ import annotations

from itertools import chain, product
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Tokens = tuple[str, ...]
type Pair = tuple[Tokens, Tokens]
type Places = dict[Tokens, int]
type Neighbors = tuple[str, str]
type Sizes = dict[str, set[int]]
type Evidence = tuple[str, str, int, int, int, str, str, int, int]
type Teachers = dict[Tokens, dict[Tokens, int]]

# Mask bit D permits an origin learned from exactly the set D of row classes.
# For example, bit 3 permits the union of classes 1 and 2. Bit zero is the
# empty set. Literal agreement needs no teacher.
CLASSES = (1, 2, 4)
ALL = sum(CLASSES)
LITERAL = (1 << (ALL + 1)) - 1


def domains(page: int, teachers: int) -> int:
    """Move each admissible teaching set onto a page it could not include."""
    part = CLASSES[page % len(CLASSES)]
    return sum(
        1 << (domain | part)
        for domain in range(ALL)
        if not domain & part and teachers & (1 << domain)
    )


def line(s: str) -> Tokens:
    """Fold before checking the characters. Capitals distinguish both sentinels."""
    row = s.rstrip("\n").casefold()
    return ("START", *row.split(" "), "END") if row else ("START", "END")


def unique(a: Tokens, b: Tokens) -> Places:
    """Take only unique complete phrases in the joined rows, even for overlaps.

    A positive position is in a, a negative one in b. Neither can start at 0.
    """
    index: Places = {}
    for row, sign in ((a, 1), (b, -1)):
        for start in range(1, len(row) - 1):
            for stop in range(start + 1, min(len(row), start + 4)):
                if not row[stop - 1].isalpha():
                    break
                phrase = row[start:stop]
                index[phrase] = 0 if phrase in index else start * sign
    return index


def neighbors(row: Tokens, p: int, item: Tokens) -> Neighbors:
    """Read the two words just outside a placement, including boundaries."""
    return row[p - 1], row[p + len(item)]


def equal_edges(a: Tokens, b: Tokens, places: Places) -> Iterator[Pair]:
    """Join all possible literal observations by their two immediate neighbors."""
    right: dict[Neighbors, list[Tokens]] = {}
    for phrase, p in places.items():
        if p < 0:
            right.setdefault(neighbors(b, -p, phrase), []).append(phrase)
    for x, p in places.items():
        if p > 0:
            for y in right.get(neighbors(a, p, x), []):
                if set(x).isdisjoint(y):
                    yield x, y


def starts(pieces: Iterable[Tokens]) -> Sizes:
    """List the sizes possible after the initial word of an origin."""
    out: Sizes = {}
    for phrase in pieces:
        out.setdefault(phrase[0], set()).add(len(phrase))
    return out


def possible(row: Tokens, sizes: Sizes) -> Iterator[tuple[Tokens, int]]:
    """Find candidate origins, including repeated phrases in this row."""
    for i, word in enumerate(row):
        if word in sizes:
            for width in sizes[word]:
                if i + width < len(row):
                    yield row[i : i + width], i


class Origin(NamedTuple):
    """One candidate placement of a teaching pair."""

    left: Tokens
    right: Tokens
    p: int
    q: int
    teachers: int


class Index(NamedTuple):
    """Group known correspondences by their ordinary spelling."""

    links: Teachers
    ordinary: Sizes
    simple: Sizes

    @classmethod
    def build(cls, links: Teachers) -> Index:
        """Keep both lookups independent of the current paragraph."""
        return cls(
            links, starts(links), starts(y for pairs in links.values() for y in pairs)
        )

    def matches(self, a: Tokens, b: Tokens, page: int) -> Iterator[Origin]:
        """Align complete occurrences available to this page."""
        allowed = 1 << (ALL ^ CLASSES[page % len(CLASSES)])
        where: dict[Tokens, list[int]] = {}
        for y, q in possible(b, self.simple):
            where.setdefault(y, []).append(q)
        for x, p in possible(a, self.ordinary):
            if x not in self.links:
                continue
            options = self.links[x]
            for y in options.keys() & where.keys():
                if options[y] & allowed:
                    for q in where[y]:
                        yield Origin(x, y, p, q, options[y])


def adjacent(a: Tokens, b: Tokens, origin: Origin) -> Iterator[Pair]:
    """Require a common literal Mass on the free side of the candidate."""
    left, right, p, q, _ = origin
    end_left, end_right = p + len(left), q + len(right)
    for w, v in product(range(1, 4), repeat=2):
        if p > w and q > v and a[p - w - 1] == b[q - v - 1]:
            yield a[p - w : p], b[q - v : q]
        if (
            end_left + w < len(a)
            and end_right + v < len(b)
            and a[end_left + w] == b[end_right + v]
        ):
            yield a[end_left : end_left + w], b[end_right : end_right + v]


def learned(
    a: Tokens, b: Tokens, origins: Iterable[Origin], places: Places
) -> dict[Pair, int]:
    """Collect every independent way the same words can be placed on a row pair."""
    out: dict[Pair, int] = {}
    for origin in origins:
        forbidden = set(origin.left + origin.right)
        for x, y in adjacent(a, b, origin):
            if (
                places.get(x, 0) > 0
                and places.get(y, 0) < 0
                and set(x).isdisjoint(y)
                and forbidden.isdisjoint(x)
                and forbidden.isdisjoint(y)
            ):
                out[(x, y)] = out.get((x, y), 0) | origin.teachers
    return out


def observe(
    a: Tokens, b: Tokens, page: int, level: int, index: Index | None
) -> Iterator[Evidence]:
    """Record the placement once, including its earliest possible teaching sets."""
    if index is None:
        places = unique(a, b)
        proposals = dict.fromkeys(equal_edges(a, b, places), LITERAL)
    else:
        matches = index.matches(a, b, page)
        first = next(matches, None)
        if first is None:
            return
        places = unique(a, b)
        proposals = learned(a, b, chain((first,), matches), places)
    for (x, y), teachers in proposals.items():
        p, q = places[x], -places[y]
        yield (
            " ".join(x),
            " ".join(y),
            page,
            p - 1,
            q - 1,
            " ".join(neighbors(a, p, x)),
            " ".join(neighbors(b, q, y)),
            level,
            domains(page, teachers),
        )
