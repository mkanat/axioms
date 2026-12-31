"""Compare an article, names in it and names under which it is mentioned."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.phrasing.descriptions.align import Examples, Reading
from ai.training.phrasing.evidence import EARLY, NO_ROWS, outside, read
from ai.training.phrasing.placements import (
    Cues,
    Name,
    candidates,
    cues_for,
    neighbors,
    observe,
    occurrences,
    sample,
)
from ai.training.phrasing.run import ranks
from ai.training.subjects.run import fit, query

if TYPE_CHECKING:
    from ai.training.definitions.run import Corpus
    from ai.training.phrasing.evidence import Support
    from ai.training.phrasing.placements import Row
    from ai.training.subjects.run import Choice, Subject, Text


LIMIT = 2048
MISSING = LIMIT + 1


class Places(NamedTuple):
    """Positions of one cue in the proposed answer's introduction and the subject's."""

    opening: int
    before: int
    after: int


class Answer(NamedTuple):
    """Observe both placements and any extra evidence from the other rows."""

    title: str
    row: int
    original: bool
    local: bool
    at: int
    back: int
    ending: int
    outside: Support
    positions: dict[int, Places]


class Survey(NamedTuple):
    """Keep direct evidence and inferred descriptive words separate."""

    prompt: str
    row: int
    title: str
    prior: str
    cues: list[int]
    forward: Reading
    backward: Reading
    choices: list[Answer]


EMPTY = Reading((), 0, 0, [], [])


def article(book: Corpus, row: int) -> list[int]:
    """Use a wider interval of the abstract than in the first study."""
    table = book.table
    a, b = table.starts[row : row + 2]
    return list(table.text[a : min(a + LIMIT, b - 1)])


def included(text: list[int], words: list[int]) -> list[Name]:
    """Track repeated mentions, preserving each Collection's width."""
    width = len(words)
    return [
        Name("", n, n + width)
        for n, x in enumerate(text)
        if x == words[0] and text[n : n + width] == words
    ]


def positions(
    origins: Cues,
    own: list[int],
    shared: list[tuple[int, int]],
    names: list[Name],
) -> dict[int, Places]:
    """Measure distance on either side of a name, using the nearer edge."""
    start: dict[int, int] = {}
    for i, x in origins.positions(own):
        start.setdefault(x, i)
    prior: dict[int, int] = {}
    later: dict[int, int] = {}
    for i, x in shared:
        for n in names:
            distance = n.offset(i)
            if distance > 0:
                prior[x] = min(prior.get(x, MISSING), distance)
            if distance < 0:
                later[x] = min(later.get(x, MISSING), -distance)
    return {
        x: Places(start.get(x, MISSING), prior.get(x, MISSING), later.get(x, MISSING))
        for x in origins.cues
    }


def additional(f: Reading, b: Reading) -> list[int]:
    """Collect possible descriptors for the decision and its controls."""
    return [w.code for ls in (f.ranked, b.ranked, f.frequent) for w in ls[:2]]


def earlier(
    book: Corpus,
    prompt: list[int],
    subject: Subject,
    options: list[Choice],
    observed: dict[str, Support],
) -> tuple[str, set[str]]:
    """Recover exactly the previous joint decision and its candidate inventory."""
    old: dict[str, list[Name]] = defaultdict(list)
    for n in candidates(options):
        old[n.title].append(n)
    scores = {
        e.title: ranks(e, e)["joint"]
        for e in read(book, prompt, subject, old, observed)
    }
    return max(scores, key=lambda x: scores[x], default=""), set(scores)


class Scope:
    """Keep the subject and observations that are independent of the prompt words."""

    def __init__(self, book: Corpus, text: Text, subject: Subject) -> None:
        """Collect article titles and candidate answers over an extended interval."""
        self.subject = subject
        self.book = book
        self.words = book.table.encode(subject.title.split())
        self.other: list[Row] = observe(book, text.case, subject.title)
        self.source = article(book, subject.row)
        self.local = {
            n.title
            for n in neighbors(book, text.case, tuple(self.source), Name("", 0, 0))
        }
        self.reverse = self.reverse_titles(text)

    def reverse_titles(self, text: Text) -> set[str]:
        """Find headings whose own introductions mention the subject."""
        table = self.book.table
        rows: dict[str, int] = {}
        for pos in sample(list(occurrences(table, self.subject.title))):
            row = table.row(pos)
            name = self.book.names[row]
            if not name or row == self.subject.row or self.book.pages[name] != row:
                continue
            codes = table.encode(name.split())
            if min(codes) <= 0 or min(text.case[codes[0]], text.case[codes[-1]]) <= 0:
                continue
            offset = pos - table.starts[row]
            if offset + len(self.words) <= LIMIT:
                rows[name] = min(rows.get(name, MISSING), offset)
        if len(rows) <= 128:
            return set(rows)
        return {name for name, at in rows.items() if at <= 30}

    def choices(
        self,
        terms: list[int],
        origins: Cues,
        original: set[str],
        possible: set[str],
        other: dict[str, Support],
    ) -> list[Answer]:
        """Compare all the positions needed to make any of the proposed decisions."""
        shared = list(origins.positions(self.source))
        table = self.book.table
        found = []
        for title in sorted(possible):
            own_row = self.book.pages[title]
            own = article(self.book, own_row)
            local = title in self.local or title in original
            if not local and not any(origins.positions(own[:EARLY])):
                continue
            answer = table.encode(title.split())
            places = included(self.source, answer)
            back = included(own, self.words)
            found.append(
                Answer(
                    title,
                    own_row,
                    title in original,
                    local,
                    places[0].start if places else MISSING,
                    back[0].start if back else MISSING,
                    fit(table, terms, answer, reflected=False),
                    other.get(title, NO_ROWS),
                    positions(origins, own, shared, places),
                )
            )
        return found


class Study:
    """Apply each step independently to a single visible prompt."""

    def __init__(self, book: Corpus, text: Text) -> None:
        """Cache one subject at a time and reusable ending witnesses."""
        self.book = book
        self.text = text
        self.scope: Scope | None = None
        self.examples = Examples(book, text.case)

    def question(self, prompt: str) -> Survey:
        """Run the full sequence with no family or supplied answer names."""
        book = self.book
        words = tokenize(prompt).split()
        terms = book.table.encode(words)
        s, options = query(book, self.text, prompt)
        if s is None:
            return Survey(prompt, -1, "", "", [], EMPTY, EMPTY, [])
        if self.scope is None or self.scope.subject.row != s.row:
            self.scope = Scope(book, self.text, s)
        cues = cues_for(book.table, terms, s)
        avoid = book.titles_in([w.casefold() for w in words])
        observed = outside(Cues(book.table, cues), self.scope.other, s, book, avoid)
        prior, original = earlier(book, terms, s, options, observed)
        possible = (original | self.scope.local | self.scope.reverse) - set(avoid)
        ahead = self.examples.learn(terms, cues, s, possible | set(avoid), before=False)
        behind = self.examples.learn(terms, cues, s, possible | set(avoid), before=True)
        origins = Cues(
            book.table, list(dict.fromkeys(cues + additional(ahead, behind)))
        )
        choices = self.scope.choices(terms, origins, original, possible, observed)
        return Survey(prompt, s.row, s.title, prior, cues, ahead, behind, choices)
