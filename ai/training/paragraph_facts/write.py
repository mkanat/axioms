"""Use two different observations of a repeated position to finish a prompt."""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.learn import (
    STOP,
    Positions,
    first_two,
    read,
)
from ai.training.paragraph_facts.placements import REACH, headings, starts_name

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.paragraph_facts.learn import Association, Document


class Link(NamedTuple):
    """Three different alignments on a common earlier position."""

    cue: Association
    proposed: str
    opposite: str
    label: str
    reverse: str
    order: int
    left: str


class Rules:
    """Keep recurring neighbors from longer and two-token rows apart."""

    def __init__(self, stride: int = 8) -> None:
        """Use the more strongly supported width and the more selective word."""
        self.prose = Positions(read(stride, "long"), more=True)
        self.labels = [
            Positions(read(stride, view), more=True) for view in ("left", "right")
        ]
        self.left = headings(stride)

    def link(self, other_words: list[str]) -> Link | None:
        """Move from a visible word to an earlier column and its other occupants."""
        cue = self.prose.cue(other_words)
        if not cue:
            return None
        key = (cue.width, cue.side)
        opposite = (cue.width, 1 - cue.side)
        if key not in self.left or opposite not in self.prose.origins:
            return None
        candidates = [
            (m.origins[key].difference, i)
            for i, m in enumerate(self.labels)
            if key in m.origins and opposite in m.origins
        ]
        if not candidates:
            return None
        _, order = max(candidates)
        labels = self.labels[order].origins
        return Link(
            cue,
            self.prose.origins[key].cue,
            self.prose.origins[opposite].cue,
            labels[key].cue,
            labels[opposite].cue,
            order,
            self.left[key],
        )


class Draw(NamedTuple):
    """An observed Mass and its original paragraph number."""

    value: str = ""
    row: int = -1


class Spellings(NamedTuple):
    """Direct positions and a change of origin to the short rows."""

    opening: Draw
    label: Draw
    other: Draw
    reverse: Draw

    def chosen(self) -> Draw:
        """Prefer an explicit matching pair over the first position alone."""
        return self.label if self.label.value else self.opening

    def crossed(self) -> Draw:
        """Use the competing earlier position and its short label."""
        return self.reverse if self.reverse.value else self.other


def from_opening(rows: Document, link: Link) -> Spellings:
    """Find corresponding spellings in the introduction and in two-token rows."""
    cue = link.cue
    pair = first_two(rows[0]).get(cue.width, [])
    direct = {i: Draw(word, 0) for i, word in enumerate(pair)}
    labels: dict[str, Draw] = {}
    for j, row in enumerate(rows[1:], 1):
        words = row.split()
        if len(words) == 2:
            w = words[1 - link.order]
            if len(w) == cue.width and w.isdecimal():
                labels.setdefault(words[link.order].casefold(), Draw(w, j))
    return Spellings(
        direct.get(cue.side, Draw()),
        labels.get(link.label, Draw()),
        direct.get(1 - cue.side, Draw()),
        labels.get(link.reverse, Draw()),
    )


class Name(NamedTuple):
    """An uppercase-initial Collection in the text with a possible left neighbor."""

    name: str
    start: int
    stop: int
    paragraph: int
    token: int
    before: str


def names(words: list[str], row: int, offset: int) -> Iterator[Name]:
    """Retain whole runs of tokens with initial capitals, preserving case."""
    start = 0
    while start < len(words):
        if not starts_name(words[start]):
            start += 1
            continue
        stop = start + 1
        while stop < len(words) and starts_name(words[stop]):
            stop += 1
        previous = words[start - 1].casefold() if start else ""
        yield Name(
            " ".join(words[start:stop]),
            start + offset,
            stop + offset,
            row,
            start,
            previous,
        )
        start = stop


class Offer(NamedTuple):
    """A place proposed for one answer and two signed distances from it."""

    name: Name
    anchor: int | None
    number: int | None

    def priority(self) -> tuple[int, int, int, int]:
        """Prefer a joint witness, then the word, then the shorter displacement."""
        d = self.anchor if self.anchor is not None else self.number
        return (
            int(self.anchor is not None),
            int(self.number is not None),
            -abs(d) if d is not None else 0,
            -self.name.start,
        )


class Article:
    """Use the same occurrences under different choices of row boundaries."""

    def __init__(self, rows: Document) -> None:
        """Keep local and document-level positions."""
        self.intervals: list[Name] = []
        self.paragraphs: list[int] = []
        self.sentences: list[int] = []
        self.locations: dict[str, list[int]] = defaultdict(list)
        unit = 0
        for j, row in enumerate(rows):
            words = row.split()
            self.intervals.extend(names(words, j, len(self.paragraphs)))
            for word in words:
                self.locations[word.casefold()].append(len(self.paragraphs))
                self.paragraphs.append(j)
                self.sentences.append(unit)
                unit += word in STOP
            unit += 1

    def closest(self, span: Name, word: str, unit: str, sign: int) -> int | None:
        """Return the nearest admissible signed distance from a whole Collection."""
        occurrences = self.locations.get(word)
        if not occurrences:
            return None
        gap = bisect_left(occurrences, span.start)
        positions = []
        if gap and sign >= 0:
            positions.append(occurrences[gap - 1])
        if sign <= 0:
            after = bisect_left(occurrences, span.stop, gap)
            if after < len(occurrences):
                positions.append(occurrences[after])
        available = []
        for p in positions:
            if (
                unit in {"sentence", "lead"}
                and self.sentences[p] != self.sentences[span.start]
            ):
                continue
            if unit == "paragraph" and self.paragraphs[p] != span.paragraph:
                continue
            d = span.start - p if p < span.start else span.stop - 1 - p
            if abs(d) <= REACH:
                available.append(d)
        return min(available, key=abs, default=None)

    def choose(
        self,
        origin: str,
        left: str,
        number: str = "",
        *,
        sign: int = 1,
        unit: str = "sentence",
    ) -> Offer | None:
        """Try every name without knowing the required words or the answer length."""
        offers = []
        for span in self.intervals:
            if unit == "lead" and span.paragraph:
                break
            if left and span.before != left:
                continue
            anchor = self.closest(span, origin, unit, sign)
            index = self.closest(span, number, unit, 0)
            item = Offer(span, anchor, index)
            if unit == "first":
                return item
            if anchor is not None or index is not None:
                offers.append(item)
        return max(offers, key=Offer.priority, default=None)

    def popular(self, left: str) -> Offer | None:
        """Prefer a whole name as often observed in this position as possible."""
        candidates = [q for q in self.intervals if q.before == left]
        counts = Counter(q.name.casefold() for q in candidates)
        leader = max(candidates, key=lambda q: counts[q.name.casefold()], default=None)
        return Offer(leader, None, None) if leader else None

    def independent(self, origin: str, left: str, number: str) -> Offer | None:
        """Allow different occurrences of a name to support the two displacements."""
        words: dict[str, Offer] = {}
        dates: dict[str, Offer] = {}
        for span in self.intervals:
            key = span.name.casefold()
            if span.before != left:
                continue
            cue = self.closest(span, origin, "sentence", 1)
            date = self.closest(span, number, "sentence", 0)
            if cue is not None and (
                key not in words or abs(cue) < abs(words[key].anchor or 0)
            ):
                words[key] = Offer(span, cue, None)
            if date is not None and (
                key not in dates or abs(date) < abs(dates[key].number or 0)
            ):
                dates[key] = Offer(span, None, date)
        entries = [
            Offer(w.name, w.anchor, dates[k].number if k in dates else None)
            for k, w in words.items()
        ]
        return max(entries or list(dates.values()), key=Offer.priority, default=None)


def options(r: Article, link: Link, d: Spellings) -> dict[str, Offer | None]:
    """Use the same article for each step and its controls."""
    preferred = link.proposed
    literal = link.cue.cue
    left = link.left
    chosen = d.chosen().value
    return {
        "first": r.choose("", left, unit="first"),
        "popular": r.popular(left),
        "lead": r.choose(preferred, left, d.opening.value, unit="lead"),
        "lead_word": r.choose(preferred, left, unit="lead"),
        "literal": r.choose(literal, left),
        "literal_year": r.choose(literal, left, chosen),
        "word": r.choose(preferred, left),
        "opening": r.choose(preferred, left, d.opening.value),
        "both": r.choose(preferred, left, chosen),
        "independent": r.independent(preferred, left, chosen),
        "number": r.choose("", left, chosen),
        "crossed": r.choose(preferred, left, d.crossed().value),
        "opposite": r.choose(link.opposite, left, chosen),
        "no_left": r.choose(preferred, "", chosen),
        "nearest": r.choose(literal, ""),
        "unsigned": r.choose(preferred, left, chosen, sign=0),
        "reflected": r.choose(preferred, left, chosen, sign=-1),
        "paragraph": r.choose(preferred, left, chosen, unit="paragraph"),
        "flat": r.choose(preferred, left, chosen, unit="flat"),
    }


def unmatched(title: str, prompt: str) -> list[str]:
    """Return the prompt outside the supplied subject."""
    if title in prompt:
        return tokenize(prompt.replace(title, " ", 1)).casefold().split()
    words = tokenize(prompt).casefold().split()
    subject = tokenize(title).casefold().split()
    for k in range(len(words) - len(subject) + 1):
        if words[k : k + len(subject)] == subject:
            return words[:k] + words[k + len(subject) :]
    raise ValueError("The subject does not occur intact in the prompt")
