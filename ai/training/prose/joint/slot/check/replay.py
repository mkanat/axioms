"""Replay signed placements directly in source order, independent of the writer."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable

type Sequence = tuple[int, ...]
type Witnesses = dict[Sequence, list[int]]


class Book:
    """Plain paragraph rows with an article number and all spelling occurrences."""

    text: Sequence
    article: Sequence
    posts: dict[int, list[int]]

    def __init__(self, rows: Iterable[tuple[int, Sequence]]) -> None:
        """Start the Mass addresses at two, keeping a zero after each source paragraph."""
        text, pages = [0, 0], [0, 0]
        self.posts = {}
        for page, words in rows:
            if not words or 0 in words:
                raise ValueError("Expected nonempty paragraphs of positive Masses")
            for word in words:
                self.posts.setdefault(word, []).append(len(text))
                text.append(word)
            text.append(0)
            pages.extend([page] * (len(words) + 1))
        self.text = tuple(text)
        self.article = tuple(pages)

    def count(self, word: int) -> int:
        """Count all occurrences, including the donor's article."""
        return len(self.posts.get(word, []))


class Opening(NamedTuple):
    """The first alignment, supplied by the one-difference experiment."""

    number: int
    length: int
    d: int
    donor: int
    x: int
    y: int
    z: int

    @property
    def alternative(self) -> int:
        """The comparison displacement is always distinct from d."""
        return 3 if self.d == 2 else 2


def opening(
    book: Book, prefix: Sequence, number: int, length: int, donor: int
) -> Opening | None:
    """Find the mismatch afresh even when the source voted at several offsets."""
    known = book.text[donor + 1 - length : donor + 1]
    if not 0 < length <= len(prefix) or len(known) != length or 0 in known:
        raise ValueError("Invalid donor extent")
    (d,) = (i for i in range(1, length + 1) if known[-i] != prefix[-i])
    if not 2 <= d < length:
        raise ValueError("The donor did not preserve the final Mass and outer match")
    x, y, z = prefix[-d], known[-d], book.text[donor + 1]
    if (
        d > 5
        or not z
        or z in {x, y}
        or not 1 <= book.count(x) <= 2048
        or not 1 <= book.count(y) <= 2048
    ):
        return None
    return Opening(number, length, d, donor, x, y, z)


class Vote(NamedTuple):
    """One X site has one vote, irrespective of its number of Y partners."""

    size: int
    mass: int
    votes: int
    origin: int


EMPTY = Vote(0, 0, 0, 0)
RULES = (
    "exact",
    "every",
    "shared",
    "distinct",
    "matched",
    "frequency",
    "closest",
    "moved",
    "reversed",
    "allow",
    "other",
)


def elect(book: Book, o: Opening, offsets: list[int], rule: str) -> Vote:
    """Resolve ties by the insertion order of origins in the article stream."""
    if not offsets:
        return EMPTY
    d = o.alternative if rule == "other" else o.d
    counts = Counter(book.text[t + d] for t in offsets)
    if rule == "frequency":
        choice = max(counts, key=book.count)
    elif rule == "closest":
        choice = min(counts, key=lambda f: abs(book.count(f) - book.count(o.z)))
    else:
        choice = max(counts, key=counts.__getitem__)
    first = next(t for t in offsets if book.text[t + d] == choice)
    return Vote(len(offsets), choice, counts[choice], first)


def supporters(book: Book, o: Opening, d: int) -> dict[str, Witnesses]:
    """List all positive witnesses for each Y comparison, keyed by interior."""
    w = book.text
    checks: dict[str, Witnesses] = {
        key: defaultdict(list)
        for key in ("shared", "distinct", "exact", "moved", "reversed")
    }
    for t in book.posts[o.y]:
        if book.article[t] == book.article[o.donor]:
            continue
        if t >= d and w[t - d] == o.z and 0 not in w[t - d : t]:
            checks["reversed"][w[t - d + 1 : t]].append(t)
        if 0 in w[t + 1 : t + d + 1]:
            continue
        b = w[t + 1 : t + d]
        checks["shared"][b].append(t)
        checks["exact" if w[t + d] == o.z else "distinct"][b].append(t)
        if w[t + d + 1] == o.z:
            checks["moved"][b].append(t)
    return checks


def first_pair(book: Book, ys: Witnesses, b: Sequence, x_position: int) -> int:
    """Return the earliest qualifying Y origin outside this X's article."""
    page = book.article[x_position]
    return next((t for t in ys.get(b, []) if book.article[t] != page), 0)


class Ballots(NamedTuple):
    """All eligible X addresses and earliest exact Y partners per address."""

    choices: dict[str, list[int]]
    partner: dict[int, int]


def ballots(book: Book, o: Opening, d: int) -> Ballots:
    """Intersect signed positions, keeping the donor spelling out of most votes."""
    checks = supporters(book, o, d)
    q = book.text[o.donor + 2 - o.d : o.donor + 1]
    choices: dict[str, list[int]] = {k: [] for k in RULES}
    paired: dict[int, int] = {}
    for t in book.posts[o.x]:
        if (
            book.article[t] == book.article[o.donor]
            or 0 in book.text[t + 1 : t + d + 1]
        ):
            continue
        f = book.text[t + d]
        b = book.text[t + 1 : t + d]
        if b == q or f in {o.x, o.y}:
            continue
        if y := first_pair(book, checks["exact"], b, t):
            choices["allow"].append(t)
            if f != o.z:
                choices["exact"].append(t)
                paired[t] = y
        if f != o.z and d == o.d:
            choices["every"].append(t)
            for key in ("shared", "distinct", "moved", "reversed"):
                if first_pair(book, checks[key], b, t):
                    choices[key].append(t)
    choices["frequency"] = choices["closest"] = choices["shared"]
    choices["matched"] = choices["shared"][: len(paired)]
    return Ballots(choices, paired)


def evidence(
    book: Book, o: Opening, d: int, linked: dict[int, int], winner: Vote
) -> tuple[int, int]:
    """Check distinct winning pages and interiors, then unrestricted exposure."""
    if not winner.origin:
        return 0, 0
    w = book.text
    q = w[o.donor + 2 - o.d : o.donor + 1]
    sites = [s for s in linked if w[s + d] == winner.mass]
    pages = {book.article[s] for s in sites}
    settings = {w[s + 1 : s + d] for s in sites}
    flags = int(len(pages) > 1) + 2 * int(len(settings) > 1)
    for p in book.posts[o.x]:
        b = w[p + 1 : p + o.d + 1]
        if 0 not in b and b[-1] == winner.mass:
            flags |= 4
            if b[:-1] == q:
                flags |= 8
    return linked[winner.origin], flags


class Result(NamedTuple):
    """Predictions ordered by the ballot names and the two positional checks."""

    query: Opening
    votes: dict[str, Vote]
    direct: tuple[int, int]
    other: tuple[int, int]

    def flat(self) -> Sequence:
        """Flatten to the writer's ordered fields for an exhaustive comparison."""
        fields = (item for key in RULES for item in self.votes[key])
        return (*self.query, *fields, *self.direct, *self.other)


def decide(book: Book, o: Opening) -> Result:
    """Use the same opening for every decision and for the alternate displacement."""
    a = ballots(book, o, o.d)
    b = ballots(book, o, o.alternative)
    a.choices["other"] = b.choices["exact"]
    votes = {r: elect(book, o, a.choices[r], r) for r in RULES}
    first = evidence(book, o, o.d, a.partner, votes["exact"])
    second = evidence(book, o, o.alternative, b.partner, votes["other"])
    return Result(o, votes, first, second)
