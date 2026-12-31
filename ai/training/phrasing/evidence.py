"""Separate evidence in the subject lead, the answer lead and other observations."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.phrasing.placements import Cues, candidates, cues_for, observe
from ai.training.subjects.run import fit, query
from ai.training.subjects.study import contains

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.definitions.run import Corpus
    from ai.training.phrasing.placements import Name, Row
    from ai.training.subjects.run import Subject, Text

EARLY = 20
CLOSE = 5
KEEP = 24


class Support(NamedTuple):
    """Count different introductions placing this candidate near the subject."""

    both: int
    nearby: int
    right: int
    left: int
    narrow: int
    aligned: int


class Match(NamedTuple):
    """Count the prompt origins appearing in the answer lead and next to the name."""

    early: int
    near: int
    distance: int


class Evidence(NamedTuple):
    """Retain the observations for every candidate considered in a judgment."""

    title: str
    own_row: int
    at: int
    following: int
    back: bool
    words: Match
    letters: Match
    other: Support

    @property
    def local(self) -> bool:
        """Check for a proposed name in the first subject paragraph."""
        return self.at >= 0


class Request(NamedTuple):
    """Keep trial evidence separate from the reference question and topic."""

    prompt: str
    subject: str
    row: int
    cues: tuple[str, ...]
    observations: list[Evidence]


def outside(
    interest: Cues,
    samples: list[Row],
    focus: Subject,
    book: Corpus,
    avoid: dict[str, int],
) -> dict[str, Support]:
    """Count each article once per candidate per kind of placement."""
    votes: dict[str, list[set[int]]] = {}
    for obs in samples:
        if obs.number == focus.row:
            continue
        cues = list(interest.positions(obs.words))
        for span in obs.names:
            key = span.title
            if key in avoid or obs.number == book.pages[key]:
                continue
            if key not in votes:
                votes[key] = [set() for _ in Support._fields]
            together, near, right, left, narrow, aligned = votes[key]
            together.add(obs.number)
            for i, _ in cues:
                distance = span.offset(i)
                if not (0 < abs(distance) <= CLOSE and obs.subject.offset(i)):
                    continue
                near.add(obs.number)
                (right if distance > 0 else left).add(obs.number)
                if abs(distance) <= 2:
                    narrow.add(obs.number)
                if abs(obs.subject.offset(i)) <= CLOSE:
                    aligned.add(obs.number)

    return {k: Support(*(len(s) for s in v)) for k, v in votes.items()}


def compare(
    interest: Cues,
    own: list[int],
    source: list[int],
    positions: list[Name],
    *,
    literal: bool,
) -> Match:
    """Check both the description of a name and where it occurs within the subject."""
    early = {x for _, x in interest.positions(own[:EARLY], literal=literal)}
    nearest = 1000
    close: set[int] = set()
    if positions:
        for i, x in interest.positions(source, literal=literal):
            for span in positions:
                d = abs(span.offset(i))
                if d:
                    nearest = min(d, nearest)
                    if d <= CLOSE:
                        close.add(x)
    return Match(len(early), len(close), nearest)


def frequent(support: dict[str, Support]) -> set[str]:
    """Keep the most often attested names with and without an observed prompt cue."""
    choices = sorted(support)
    any_position = sorted(choices, key=lambda x: support[x].both, reverse=True)
    near = sorted(
        choices, key=lambda x: (support[x].nearby, support[x].both), reverse=True
    )
    return set(any_position[:KEEP]) | set(near[:KEEP])


NO_ROWS = Support(0, 0, 0, 0, 0, 0)


def read(
    book: Corpus,
    terms: list[int],
    focus: Subject,
    main: dict[str, list[Name]],
    other: dict[str, Support],
) -> Iterator[Evidence]:
    """Look up each candidate's introduction after selecting it by its positions."""
    interest = Cues(book.table, cues_for(book.table, terms, focus))
    source = book.text(focus.row)
    name = book.table.encode(focus.title.split())
    for answer in sorted(set(main) | frequent(other)):
        own_row = book.pages[answer]
        own = book.text(own_row)
        places = main.get(answer, [])
        ids = book.table.encode(answer.split())
        yield Evidence(
            answer,
            own_row,
            places[0].start if places else -1,
            fit(book.table, terms, ids, reflected=False),
            contains(own, name),
            compare(interest, own, source, places, literal=True),
            compare(interest, own, source, places, literal=False),
            other.get(answer, NO_ROWS),
        )


class Study:
    """Reuse evidence about an article independently of the prompts that reached it."""

    def __init__(self, book: Corpus, text: Text) -> None:
        """Store only the last subject's other observed positions."""
        self.book = book
        self.text = text
        self.last = ""
        self.sample: list[Row] = []

    def question(self, prompt: str) -> Request:
        """Derive the candidate evidence without any question-family information."""
        book = self.book
        words = tokenize(prompt).split()
        ids = book.table.encode(words)
        focus, choices = query(book, self.text, prompt)
        if focus is None:
            return Request(prompt, "", -1, (), [])
        interest = Cues(book.table, cues_for(book.table, ids, focus))
        if self.last != focus.title:
            self.sample = observe(book, self.text.case, focus.title)
            self.last = focus.title
        avoid = book.titles_in([w.casefold() for w in words])
        other = outside(interest, self.sample, focus, book, avoid)
        main: dict[str, list[Name]] = defaultdict(list)
        for span in candidates(choices):
            main[span.title].append(span)
        records = list(read(book, ids, focus, main, other))
        cues = tuple(book.table.words[x] for x in interest.cues)
        return Request(prompt, focus.title, focus.row, cues, records)
