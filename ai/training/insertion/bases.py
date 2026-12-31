"""Choose a complete short continuation before changing any intervals."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.run import occurrences, sample

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.beyond.run import Writer
    from ai.training.completion.index import Index

type Words = tuple[int, ...]
type Books = dict[int, int]
type Evidence = dict[tuple[int, int, int], Books]
type Rank = tuple[float, int, int, int]
SOURCES = 16_384
ORIGINS = 32_768


class Base(NamedTuple):
    """One complete ending after an occurrence of the prompt's last Mass."""

    body: Words
    pos: int
    width: int
    aligned: int
    book: int


class Selection(NamedTuple):
    """A base and the earlier origin corroborating its first positions."""

    base: Base
    cue: int
    slot: int
    sites: Words
    repeated: int
    rank: Rank


def cues(table: Index, words: Words) -> Words:
    """Choose up to three distinct early Masses without looking at a paired prompt."""
    eligible = {
        x
        for x in words[:-4]
        if 32 <= table.frequency(x) <= 1_500_000 and table.words[x].isalpha()
    }
    return tuple(sorted(eligible, key=lambda x: (table.frequency(x), x))[:3])


def proposals(w: Writer, prompt: Words, blocked: set[int]) -> Iterator[Base]:
    """Sample suffix occurrences and retain the attached ending through its period."""
    table = w.table
    t = table.text
    for width in range(1, min(len(prompt), 3) + 1):
        for pos in sample(table.witnesses(prompt, width), SOURCES):
            for end in range(pos + 1, min(pos + 10, len(t))):
                if not table.words[t[end]].isalpha():
                    break
            if t[end] != w.period or end - pos < 6:
                continue
            body = tuple(t[pos + 1 : end])
            if (
                body[0] in prompt[-3:]
                or not blocked.isdisjoint(body)
                or len(set(body)) != len(body)
                or not w.end_ok(body[-1])
            ):
                continue
            start = table.starts[table.row(pos)]
            same = [
                pos - j >= start and t[pos - j] == x
                for j, x in enumerate(reversed(prompt))
            ]
            length = same.index(False) if False in same else len(prompt)
            yield Base(body, pos, length, sum(same), w.book(pos))


def candidates(w: Writer, prompt: Words, blocked: set[int]) -> list[Base]:
    """Prefer the longest suffix match per ending, then aligned Masses."""
    result: dict[Words, Base] = {}
    for b in proposals(w, prompt, blocked):
        previous = result.get(b.body)
        if previous is None or (b.width, b.aligned, -b.pos) > (
            previous.width,
            previous.aligned,
            -previous.pos,
        ):
            result[b.body] = b
    return list(result.values())


def count(w: Writer, last: int, origins: Words, wanted: set[int]) -> Evidence:
    """Observe x ... y and also x ... F ... y in one unbroken sentence interval."""
    evidence: Evidence = defaultdict(dict)
    t = w.table.text
    stops = {0, w.period, w.table.ids.get("?"), w.table.ids.get("!")}
    for x in origins:
        for pos in sample(w.table.witnesses([x], 1), ORIGINS):
            for j in range(pos + 1, min(pos + 25, len(t))):
                if t[j] in stops:
                    break
                y = t[j]
                if y not in wanted:
                    continue
                book = w.book(pos)
                evidence[(x, y, 0)].setdefault(book, j)
                for gap in range(1, min(4, j - pos)):
                    if t[j - gap] == last:
                        evidence[(x, y, gap)].setdefault(book, j)
    return evidence


def independent(books: Books, source: int) -> int:
    """Count books other than the one supplying the short ending."""
    return len(books) - int(source in books)


def repeat(w: Writer, b: Base) -> int:
    """Return a position of the same complete ending in another book, if any."""
    return next(
        (p for p in occurrences(w.table, (*b.body, w.period)) if w.book(p) != b.book),
        -1,
    )


@dataclass
class Scorer:
    """Share exact candidates and whole-ending evidence across comparisons."""

    writer: Writer
    prompt: Words
    pool: list[Base]
    repetitions: dict[Words, int]

    def evidence(self, origins: Words) -> Evidence:
        """Share the same proximity observations when dropping a constraint."""
        wanted = {y for b in self.pool for y in b.body[:3] if y not in self.prompt}
        return count(self.writer, self.prompt[-1], origins, wanted)

    def ordered(
        self, origins: Words, votes: Evidence, *, positioned: bool
    ) -> list[Selection]:
        """Measure the evidence for an earlier Mass at the beginning of the answer."""
        t = self.writer.table
        result: list[Selection] = []
        for b in self.pool:
            best: Selection | None = None
            for x in origins:
                total = strongest = 0.0
                sites: Words = ()
                slot = 0
                for k, y in enumerate(b.body[:3], 1):
                    books = votes.get((x, y, k if positioned else 0), {})
                    if independent(books, b.book) < 2:
                        continue
                    all_books = votes[(x, y, 0)]
                    strength = (independent(all_books, b.book) - 1) / (
                        t.frequency(x) + t.frequency(y)
                    )
                    total += strength
                    if strength > strongest:
                        strongest = strength
                        slot = k
                        sites = tuple(
                            islice((p for j, p in books.items() if j != b.book), 2)
                        )
                if not slot:
                    continue
                if b.body not in self.repetitions:
                    self.repetitions[b.body] = repeat(self.writer, b)
                again = self.repetitions[b.body]
                score = total * min(b.width, 3) ** 2 * (1 + int(again >= 0))
                rank = (score, b.width, b.aligned, -b.pos)
                if best is None or rank > best.rank:
                    best = Selection(b, x, slot, sites, again, rank)
            if best:
                result.append(best)
        return sorted(result, key=lambda choice: choice.rank, reverse=True)
