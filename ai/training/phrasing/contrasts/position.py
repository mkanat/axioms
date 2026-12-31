"""Locate pairs of unseen placements differing in the middle of three Masses."""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.definitions.run import WIDTH
from ai.training.phrasing.descriptions.align import MIN_HEADINGS

if TYPE_CHECKING:
    from array import array
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.completion.index import Index
    from ai.training.definitions.run import Corpus

type Phrase = tuple[int, int, int]


class Slot(NamedTuple):
    """A complete observed placement after a three-position Collection."""

    row: int
    start: int
    phrase: Phrase
    title: str
    frequency: int


def next_name(book: Corpus, case: array[int], ids: list[int]) -> tuple[str, int] | None:
    """Return the longest known heading starting here, up to four Masses."""
    for n in range(len(ids), 0, -1):
        if min(ids[:n]) <= 0 or case[ids[n - 1]] <= 0:
            continue
        title = " ".join(book.table.words[x] for x in ids[:n])
        if title in book.pages:
            return title, n
    return None


def frequent(table: Index, case: array[int], phrase: Phrase) -> bool:
    """Require three known words, a distinctive middle and repeated placements."""
    return (
        min(phrase) > 0
        and all(table.words[x].isalpha() and case[x] <= 0 for x in phrase)
        and 1000 * table.frequency(phrase[1]) <= len(table.positions)
        and len(table.witnesses(phrase, 3)) >= MIN_HEADINGS
    )


def extract(path: Path, book: Corpus, case: array[int]) -> Iterator[Slot]:
    """Exclude familiar training completions before constructing a comparison."""
    table = book.table
    with path.open(encoding="utf-8") as stream:
        for row, text in enumerate(stream):
            words = text.split()
            ids = table.encode(words)
            for pos in range(3, len(ids)):
                x = ids[pos]
                if x <= 0 or case[x] <= 0 or not words[pos][0].isupper():
                    continue
                phrase = ids[pos - 3], ids[pos - 2], ids[pos - 1]
                if not frequent(table, case, phrase):
                    continue
                result = next_name(book, case, ids[pos : pos + WIDTH])
                if result is None:
                    continue
                name, n = result
                stop = pos + n
                if stop < len(words) and words[stop][0].isupper():
                    continue
                if not words[stop - 1][0].isupper():
                    continue
                if not table.contains(ids[pos - 3 : stop]):
                    yield Slot(row, pos, phrase, name, table.frequency(ids[stop - 1]))


class Used:
    """Use every source row, name and triple at most once in the panel."""

    def __init__(self) -> None:
        """Keep track of each kind of overlap separately."""
        self.articles: set[int] = set()
        self.names: set[str] = set()
        self.phrases: set[Phrase] = set()

    def available(self, s: Slot) -> bool:
        """Require all three elements to be fresh."""
        return (
            s.row not in self.articles
            and s.title not in self.names
            and s.phrase not in self.phrases
        )

    def take(self, s: Slot) -> None:
        """Remove a slot from further use."""
        self.articles.add(s.row)
        self.names.add(s.title)
        self.phrases.add(s.phrase)


def neighbors(a: Slot, b: Slot) -> bool:
    """Keep similar-frequency endpoints apart in distinct names and sources."""
    return (
        a.phrase != b.phrase
        and a.row != b.row
        and max(a.frequency, b.frequency) <= 4 * min(a.frequency, b.frequency)
        and not set(a.title.split()).intersection(b.title.split())
    )


def distance(a: Slot, b: Slot) -> Fraction:
    """Prefer the closest relative frequency of the two final Masses."""
    return Fraction(abs(a.frequency - b.frequency), a.frequency + b.frequency)


def unseen(table: Index, a: Slot, b: Slot) -> bool:
    """Exclude crossed placements in training as well as the actual ones."""
    return not (
        table.contains([*a.phrase, *table.encode(b.title.split())])
        or table.contains([*b.phrase, *table.encode(a.title.split())])
    )


def pair(table: Index, positions: list[Slot]) -> Iterator[tuple[Slot, Slot]]:
    """Pair from smaller groups first, without looking at the name introductions."""
    groups: dict[tuple[int, int, int], list[Slot]] = defaultdict(list)
    for s in positions:
        groups[(s.phrase[0], s.phrase[2], len(s.title.split()))].append(s)
    used = Used()
    for key in sorted(groups, key=lambda k: (len(groups[k]), k)):
        group = sorted(groups[key])
        for i, a in enumerate(group):
            if not used.available(a):
                continue
            options = [
                b for b in group[i + 1 :] if used.available(b) and neighbors(a, b)
            ]
            for b in sorted(options, key=lambda s: distance(a, s)):
                if unseen(table, a, b):
                    used.take(a)
                    used.take(b)
                    yield a, b
                    break
