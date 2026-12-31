"""Maintain exactly the visible local witnesses for a document."""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.passages.run import Match, frame, scrambled
from ai.training.passages.scale.prepare import END

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.passages.run import Frame
    from ai.training.passages.scale.prepare import Row

type Key = tuple[int, *tuple[str, ...]]


def keys(query: Frame, *, prefix: bool) -> Iterator[Key]:
    """Enumerate subsets of positions containing at least one neighbor."""
    a, left, right, b = query
    yield (3, a, left)
    yield (2, left)
    if not prefix:
        yield (15, a, left, right, b)
        yield (7, a, left, right)
        yield (14, left, right, b)
        yield (11, a, left, b)
        yield (13, a, right, b)
        yield (6, left, right)
        yield (5, a, right)
        yield (10, left, b)
        yield (12, right, b)
        yield (4, right)


@dataclass(slots=True)
class Counts:
    """Cumulative counts and the last two distinct rows with witnesses."""

    total: Counter[str] = field(default_factory=Counter)
    recent: deque[tuple[int, Counter[str]]] = field(
        default_factory=lambda: deque(maxlen=2)
    )

    def add(self, i: int, mass: str) -> None:
        """Include exactly one observation at these positions."""
        self.total[mass] += 1
        if not self.recent or self.recent[-1][0] != i:
            self.recent.append((i, Counter()))
        self.recent[-1][1][mass] += 1


def merge(match: Match, strength: tuple[int, int], counts: Counter[str]) -> Match:
    """At the strongest occupied level the witnesses are disjoint."""
    if strength > match.strength:
        return Match(strength, counts)
    if strength == match.strength:
        return Match(strength, match.counts + counts)
    return match


@dataclass
class Visible:
    """Lookup only projections requested somewhere in this document."""

    wanted: set[Key]
    any_mass: bool
    views: dict[Key, Counts] = field(default_factory=dict)
    seen: Counter[str] = field(default_factory=Counter)

    def add(self, words: list[str], i: int) -> None:
        """Keep every hole in position, unavailable as a match."""
        for j, mass in enumerate(words):
            if not mass or (not self.any_mass and not mass.isalpha()):
                continue
            self.seen[mass] += 1
            for key in keys(frame(words, j), prefix=self.any_mass):
                if key in self.wanted:
                    counts = self.views.get(key)
                    if counts is None:
                        counts = self.views[key] = Counts()
                    counts.add(i, mass)

    def align(self, query: Frame, i: int) -> tuple[Match, Match]:
        """Recover the full-document and previous two paragraph matches."""
        full, recent = Match(), Match()
        for key in keys(query, prefix=self.any_mass):
            counts = self.views.get(key)
            if counts is None:
                continue
            strength = (key[0].bit_count(), (key[0] & 6).bit_count())
            full = merge(full, strength, counts.total)
            for row, subset in counts.recent:
                if row >= i - 2:
                    recent = merge(recent, strength, subset)
        return full, recent

    def triples(self, query: Frame, answer: str) -> tuple[bool, bool]:
        """Check for visible triples with any filler and with the answer."""
        slot = False
        for key in keys(query, prefix=self.any_mass):
            if key[0] in {3, 6, 12} and key in self.views:
                slot = True
                if answer in self.views[key].total:
                    return True, True
        return slot, False


class Histories:
    """An incomplete document, its shuffled copy and unrelated training rows."""

    def __init__(self, rows: list[Row], *, any_mass: bool) -> None:
        """Preselect lookup keys. Each index begins empty."""
        wanted = {
            key
            for row in rows
            for _, (all_targets, query) in row.requests()
            if all_targets == any_mass
            for key in keys(query, prefix=any_mass)
            if all(key)
        }
        self.document = Visible(wanted, any_mass)
        self.shuffled = Visible(wanted, any_mass)
        self.unrelated = Visible(wanted, any_mass)
        self.any_mass = any_mass

    def advance(self, row: Row, decoy: tuple[str, list[str]]) -> None:
        """Never fill in an earlier answer. Mask a decoy too, if possible."""
        words = row.words.copy()
        name, other_words = decoy
        other = other_words.copy()
        if self.any_mass:
            words.append(END)
            other.append(END)
            if row.cut is not None:
                words[row.cut] = ""
                if other_words:
                    other[1 + number(f"open/{name}/{row.i}") % len(other_words)] = ""
        elif row.blank is not None:
            words[row.blank] = ""
            options = [j for j in range(1, len(other) - 1) if other[j].isalpha()]
            if options:
                other[options[number(f"{name}/{row.i}") % len(options)]] = ""
        self.document.add(words, row.i)
        self.shuffled.add(scrambled(words, row.i), row.i)
        self.unrelated.add(other, row.i)
