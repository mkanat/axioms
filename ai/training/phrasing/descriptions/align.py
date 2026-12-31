"""Use the introductory words of names witnessed next to a prompt ending."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.definitions.run import WIDTH, rare
from ai.training.phrasing.evidence import EARLY
from ai.training.phrasing.placements import RADIUS, sample
from ai.training.subjects.study import contains

if TYPE_CHECKING:
    from array import array

    from ai.training.definitions.run import Corpus
    from ai.training.subjects.run import Subject

MIN_HEADINGS = 12


class Donor(NamedTuple):
    """One heading observed beside an ending, with a separate introduction."""

    title: str
    row: int
    nearby: tuple[int, ...]
    opening: frozenset[int]


class Word(NamedTuple):
    """A spelling and the number of other headings leading to it."""

    code: int
    titles: int


class Reading(NamedTuple):
    """Learned descriptions under several controls at one observed position."""

    ending: tuple[int, ...]
    context: int
    used: int
    ranked: list[Word]
    frequent: list[Word]


def next_title(
    book: Corpus, case: array[int], edge: int, *, before: bool
) -> str | None:
    """Look left or right from a boundary, preserving the internal word order."""
    table = book.table
    for n in range(WIDTH, 0, -1):
        a, b = (edge - n, edge) if before else (edge, edge + n)
        if a < 0 or b > len(table.text):
            continue
        codes = table.text[a:b]
        if min(codes) <= 0 or min(case[codes[0]], case[codes[-1]]) <= 0:
            continue
        name = " ".join(table.words[x] for x in codes)
        if name in book.pages:
            return name
    return None


def collect(
    book: Corpus, case: array[int], ending: tuple[int, ...], *, before: bool
) -> list[Donor]:
    """Recover headings directly before or after an observed Collection."""
    table = book.table
    donors = []
    for pos in sample(list(table.witnesses(ending, len(ending)))):
        edge = pos + 1
        start = edge - len(ending)
        title = next_title(book, case, start if before else edge, before=before)
        if title is None:
            continue
        row = table.row(pos)
        a, b = table.starts[row : row + 2]
        nearby = tuple(table.text[max(start - RADIUS, a) : min(edge + RADIUS, b - 1)])
        opening = frozenset(book.text(book.pages[title])[:EARLY])
        donors.append(Donor(title, row, nearby, opening))
    return donors


def proposed(
    book: Corpus, openings: dict[str, frozenset[int]]
) -> tuple[list[Word], list[Word]]:
    """Compare repeated opening Masses against all uses and against counts alone."""
    table = book.table
    counts: Counter[int] = Counter()
    for words in openings.values():
        counts.update(words)
    options = [
        Word(code, n)
        for code, n in counts.items()
        if n >= 4
        and 30 * n >= len(openings)
        and 1000 * table.frequency(code) <= len(table.positions)
        and table.words[code].isalpha()
    ]
    repeated = sorted(options, key=lambda x: (-x.titles, x.code))
    ranked = sorted(
        repeated,
        key=lambda x: Fraction(x.titles * x.titles, table.frequency(x.code)),
        reverse=True,
    )
    return ranked, repeated


class Examples:
    """Reuse unfiltered witnesses across questions sharing the same ending."""

    def __init__(self, book: Corpus, case: array[int]) -> None:
        """Keep a small sample of observed placements for each final phrase."""
        self.book = book
        self.case = case
        self.cache: dict[tuple[tuple[int, ...], bool], list[Donor]] = {}

    def learn(
        self,
        prompt: list[int],
        cues: list[int],
        focus: Subject,
        exclude: set[str],
        *,
        before: bool,
    ) -> Reading:
        """Take other titles, preferring witnesses with a second shared origin."""
        table = self.book.table
        body = table.encode(focus.title.split())
        free = len(prompt) - (focus.start + focus.width)
        for length in range(min(3, free), 1, -1):
            ending = tuple(prompt[-length:])
            if not set(ending).intersection(cues):
                continue
            rest = prompt[: focus.start] + prompt[focus.start + focus.width : -length]
            other = rare(table, rest)
            context = other[0] if other else 0
            if 100 * table.frequency(context) > len(table.positions):
                context = 0
            key = ending, before
            if key not in self.cache:
                self.cache[key] = collect(self.book, self.case, ending, before=before)
            all_names = {}
            with_context = {}
            for d in self.cache[key]:
                if d.title in exclude or d.row == focus.row or contains(d.nearby, body):
                    continue
                all_names[d.title] = d.opening
                if context in d.nearby:
                    with_context[d.title] = d.opening
            if len(all_names) < MIN_HEADINGS:
                continue
            if len(with_context) >= MIN_HEADINGS:
                selected = with_context
            else:
                selected = all_names
                context = 0
            ranked, repeated = proposed(self.book, selected)
            return Reading(ending, context, len(selected), ranked, repeated)
        return Reading((), 0, 0, [], [])
