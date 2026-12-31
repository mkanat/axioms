"""Propose names by changing the origin from the end of a prompt to its subject."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.definitions.run import WIDTH, rare

if TYPE_CHECKING:
    from array import array
    from collections.abc import Iterator, Sequence

    from ai.training.completion.index import Index
    from ai.training.definitions.run import Corpus
    from ai.training.subjects.run import Choice, Subject

BUDGET = 8192
RADIUS = 24


class Name(NamedTuple):
    """An occurrence of a proposed answer. Stop is exclusive."""

    title: str
    start: int
    stop: int

    def offset(self, origin: int) -> int:
        """Treat a whole name as one position at its nearest edge."""
        if origin < self.start:
            return self.start - origin
        if origin >= self.stop:
            return self.stop - 1 - origin
        return 0


class Row(NamedTuple):
    """One observation of the subject, its surroundings and other names."""

    number: int
    subject: Name
    names: tuple[Name, ...]
    words: tuple[int, ...]


def maximal(names: list[Name]) -> list[Name]:
    """Discard intervals contained within longer eligible names at that place."""
    result: list[Name] = []
    latest = -1
    for name in sorted(names, key=lambda x: (x.start, -x.stop)):
        if name.stop <= latest:
            continue
        result.append(name)
        latest = name.stop
    return result


def candidates(choices: list[Choice]) -> list[Name]:
    """Use exactly the eligible names from the earlier subject experiment."""
    return maximal(
        [Name(x.title, x.at, x.at + x.size) for x in choices if x.upper and x.usual]
    )


def similar(a: str, b: str) -> bool:
    """Require an exact match or a common beginning of at least four letters."""
    n = min(len(a), len(b))
    if n < 4:
        return a == b
    length = max(4, n - 2)
    return a[:length] == b[:length]


def cues_for(table: Index, prompt: list[int], focus: Subject) -> list[int]:
    """Choose up to four less common prompt origins outside the visible title."""
    subset = prompt[: focus.start] + prompt[focus.start + focus.width :]
    return [
        x
        for x in rare(table, subset)
        if 1000 * table.frequency(x) <= len(table.positions)
    ]


class Cues:
    """Align on shared words or common initial letters learned from their Masses."""

    def __init__(self, table: Index, cues: list[int]) -> None:
        """Group eligible spellings by their first four letters."""
        self.table = table
        self.cues = tuple(cues)
        self.exact = set(cues)
        self.beginnings: dict[str, list[int]] = defaultdict(list)
        self.cached: dict[int, tuple[int, ...]] = {}
        for x in cues:
            word = table.words[x]
            if len(word) >= 4:
                self.beginnings[word[:4]].append(x)

    def matches(self, code: int) -> tuple[int, ...]:
        """Let a position support several spellings, each at most once."""
        if code not in self.cached:
            w = self.table.words[code]
            if w[:4] in self.beginnings:
                found = tuple(
                    x for x in self.beginnings[w[:4]] if similar(self.table.words[x], w)
                )
            else:
                found = (code,) if code in self.exact else ()
            self.cached[code] = found
        return self.cached[code]

    def positions(
        self, words: Sequence[int], *, literal: bool = False
    ) -> Iterator[tuple[int, int]]:
        """Locate the individual origins so distance and direction remain observable."""
        for i, w in enumerate(words):
            if literal:
                if w in self.exact:
                    yield i, w
            else:
                for x in self.matches(w):
                    yield i, x


def occurrences(table: Index, title: str) -> Iterator[int]:
    """Locate whole spellings by their final positions, up to four Masses."""
    codes = table.encode(title.split())
    size = len(codes)
    if not 1 <= size <= WIDTH or min(codes) <= 0:
        return
    found = table.witnesses(codes, min(3, size))
    for pos in found:
        if size <= 3 or table.text[pos - 3] == codes[0]:
            yield pos - size + 1


def sample(places: list[int]) -> Iterator[int]:
    """Use a deterministic spread across all observed positions."""
    size = len(places)
    if size <= BUDGET:
        yield from places
    else:
        for i in range(BUDGET):
            yield places[i * (size - 1) // (BUDGET - 1)]


def neighbors(
    book: Corpus, case: array[int], words: tuple[int, ...], focus: Name
) -> list[Name]:
    """Find capitalized headings at these positions without seeing the question."""
    result = []
    for i, word in enumerate(words):
        if case[word] <= 0 or focus.start <= i < focus.stop:
            continue
        stop = focus.start if i < focus.start else len(words)
        for j in range(min(i + WIDTH, stop), i, -1):
            if case[words[j - 1]] <= 0:
                continue
            candidate = " ".join(book.table.words[x] for x in words[i:j])
            if candidate in book.pages:
                result.append(Name(candidate, i, j))
                break
    return maximal(result)


def observe(book: Corpus, case: array[int], title: str) -> list[Row]:
    """Record other articles containing the chosen subject, bounded by punctuation."""
    table = book.table
    width = len(title.split())
    breaks = {table.ids[t] for t in [".", "!", "?"] if t in table.ids}
    rows: list[Row] = []
    for pos in sample(list(occurrences(table, title))):
        n = table.row(pos)
        left, right = table.starts[n : n + 2]
        first = max(left, pos - RADIUS)
        last = min(right - 1, pos + width + RADIUS)
        for at in range(pos - 1, first - 1, -1):
            if table.text[at] in breaks:
                first = at + 1
                break
        for at in range(pos + width, last):
            if table.text[at] in breaks:
                last = at
                break
        words = tuple(table.text[first:last])
        focus = Name(title, pos - first, pos - first + width)
        names = neighbors(book, case, words, focus)
        if names:
            rows.append(Row(n, focus, tuple(names), words))
    return rows
