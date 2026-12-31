"""Read positions around a name and the other titles aligned to each reading."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.homographs.panel import OPENING, ROOT, names

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.completion.index import Index

RADIUS = 6
COMMON = 500_000
PEERS = 12
EXAMPLES = 128
type Column = tuple[int, int]
type Frame = tuple[Column, ...]


def compare(left: int, right: int) -> int:
    """Decide only the direction of a difference."""
    return int(left > right) - int(left < right)


class Card(NamedTuple):
    """The first few words of an article, without its title suffix."""

    row: int
    mass: int
    origins: frozenset[int]
    adjacent: frozenset[tuple[int, int]]

    def without(self, hidden: set[int]) -> Card:
        """Remove words and any original adjacent pair that contains one."""
        return self._replace(
            origins=self.origins - hidden,
            adjacent=frozenset(p for p in self.adjacent if hidden.isdisjoint(p)),
        )


def description(index: Index, row: int, mass: int) -> Card:
    """Remember distinctive alphabetic forms and their immediate neighbors."""
    start, end = index.starts[row : row + 2]
    text = tuple(index.text[start : min(end - 1, start + OPENING)])
    stop = index.ids["."]
    if stop in text:
        text = text[: text.index(stop)]
    origins = frozenset(
        w
        for w in text
        if w != mass and index.frequency(w) <= COMMON and index.words[w].isalpha()
    )
    adjacent = frozenset(
        (a, b)
        for a, b in pairwise(text)
        if (a in origins or b in origins) and mass not in {a, b}
    )
    return Card(row, mass, origins, adjacent)


class Deck:
    """Index candidates for a title exchange by the words in their openings."""

    def __init__(self, index: Index) -> None:
        """Select the two pages for each name, then search the other titles."""
        self.index = index
        wanted = {title for p in names() for title in p.titles()}
        self.cards: dict[str, Card] = {}
        self.owners: dict[int, set[int]] = defaultdict(set)
        self.others: dict[int, list[Card]] = defaultdict(list)
        targets = {index.ids[p.mass.casefold()] for p in names()}
        candidates: dict[int, int] = {}
        with (ROOT / "train.titles").open(encoding="utf-8") as titles:
            for row, line in enumerate(titles):
                title = line.rstrip()
                word = title.partition(" ( ")[0].casefold()
                if not word.isalpha():
                    continue
                mass = index.ids.get(word, 0)
                if mass in targets:
                    self.owners[mass].add(row)
                    if title in wanted:
                        self.cards[title] = description(index, row, mass)
                elif len(word) >= 3 and EXAMPLES <= index.frequency(mass) <= COMMON:
                    candidates[row] = mass
        if self.cards.keys() != wanted:
            raise ValueError("Missing reference article")
        self.titles = Counter(candidates.values())
        sought = {w for card in self.cards.values() for w in card.origins}
        for row, mass in candidates.items():
            start, end = index.starts[row : row + 2]
            if mass not in index.text[start : min(start + 6, end - 1)]:
                continue
            card = description(index, row, mass)
            for w in card.origins & sought:
                self.others[w].append(card)

    def peers(self, card: Card, other: Card) -> list[Card]:
        """Prefer shared origins, shared Collections and relatively unambiguous titles."""

        def order(c: Card) -> tuple[int, int, int, int, int]:
            return (
                -len(c.origins & card.origins),
                -len(c.adjacent & card.adjacent),
                self.titles[c.mass],
                -self.index.frequency(c.mass),
                c.row,
            )

        choices = {c for w in card.origins - other.origins for c in self.others[w]}
        result = []
        seen = set()
        for c in sorted(choices, key=order):
            if c.mass not in seen:
                seen.add(c.mass)
                result.append(c)
            if len(result) == PEERS:
                break
        return result


def frame(left: Iterable[int], right: Iterable[int]) -> Frame:
    """Orient all positions relative to the name at zero."""
    before = tuple(left)[-RADIUS:]
    after = tuple(right)[:RADIUS]
    return (*enumerate(before, -len(before)), *enumerate(after, 1))


def visible(context: Frame, ignored: frozenset[int], *, prefix: bool = False) -> Frame:
    """Hide +1 and any other Masses excluded from the inquiry."""
    return tuple(
        (d, w)
        for d, w in context
        if d != 1 and (not prefix or d < 0) and w not in ignored
    )


@dataclass
class Matrix:
    """Count observed rows, positions and direct completions."""

    count: int = 0
    signed: Counter[Column] = field(default_factory=Counter)
    unordered: Counter[int] = field(default_factory=Counter)
    nexts: Counter[int] = field(default_factory=Counter)
    by_left: dict[int, Counter[int]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    by_right: dict[int, Counter[int]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    joint: dict[Column, Counter[int]] = field(
        default_factory=lambda: defaultdict(Counter)
    )

    def record(self, context: Frame) -> None:
        """Observe each occurrence as a separate row."""
        self.count += 1
        self.signed.update(context)
        self.unordered.update(w for _, w in context)
        row = dict(context)
        if 1 in row:
            self.nexts[row[1]] += 1
            if -1 in row:
                self.by_left[row[-1]][row[1]] += 1
            if 2 in row:
                self.by_right[row[2]][row[1]] += 1
            if -1 in row and 2 in row:
                self.joint[(row[-1], row[2])][row[1]] += 1

    def nearby(self, left: int, right: int) -> tuple[Counter[int], Counter[int]]:
        """Count witnesses supplying both adjacent origins and those supplying either."""
        return self.joint.get((left, right), Counter()), self.by_left.get(
            left, Counter()
        ) + self.by_right.get(right, Counter())


class Contrast(NamedTuple):
    """Two sets of observations, one per proposed reading."""

    a: Matrix
    b: Matrix

    def margin(self, context: Frame, mode: str = "signed") -> int:
        """Each column votes for the reading with the larger share of witnesses."""
        if not self.a.count or not self.b.count:
            return 0
        votes = 0
        for d, w in context:
            if mode == "bag":
                x, y = self.a.unordered[w], self.b.unordered[w]
            elif mode in {"side", "opposite"}:
                sign = compare(d, 0) * (-1 if mode == "opposite" else 1)
                x = sum(self.a.signed[(sign * i, w)] for i in range(1, RADIUS + 1))
                y = sum(self.b.signed[(sign * i, w)] for i in range(1, RADIUS + 1))
            else:
                key = (-d, w) if mode == "reverse" else (d, w)
                x, y = self.a.signed[key], self.b.signed[key]
            votes += compare(x * self.b.count, y * self.a.count)
        return votes


def observations(
    index: Index, mass: int, *, sample: bool = False
) -> Iterator[tuple[int, int, Frame]]:
    """Read the complete or an evenly spaced subset of the posting list."""
    matches = index.witnesses([mass], 1)
    positions = (
        (matches[i * len(matches) // EXAMPLES] for i in range(EXAMPLES))
        if sample
        else matches
    )
    for p in positions:
        row = index.row(p)
        start, end = index.starts[row : row + 2]
        yield (
            row,
            p,
            frame(
                index.text[max(start, p - RADIUS) : p],
                index.text[p + 1 : min(end - 1, p + 1 + RADIUS)],
            ),
        )


def same(deck: Deck, a: Card, b: Card) -> tuple[Matrix, Contrast]:
    """Assign uses by distant origins and reserve nearby positions for prediction."""
    pooled = Matrix()
    split = Contrast(Matrix(), Matrix())
    x, y = a.origins - b.origins, b.origins - a.origins
    index = deck.index
    for row, p, context in observations(index, a.mass):
        if row in deck.owners[a.mass]:
            continue
        pooled.record(context)
        start, end = index.starts[row : row + 2]
        far = set(index.text[start : max(start, p - RADIUS)])
        far.update(index.text[min(p + RADIUS + 1, end - 1) : end - 1])
        delta = len(far & x) - len(far & y)
        if delta:
            (split.a if delta > 0 else split.b).record(context)
    return pooled, split


def borrow(index: Index, peers: list[Card], mass: int) -> Matrix:
    """Change the origin to each other title. Exclude articles using the original."""
    group = Matrix()
    for other in peers:
        for row, _, context in observations(index, other.mass, sample=True):
            start, end = index.starts[row : row + 2]
            if row != other.row and mass not in index.text[start : end - 1]:
                group.record(context)
    return group
