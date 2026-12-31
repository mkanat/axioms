"""Use book, notice and letter alignments to put an unrestricted word after a quote."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.revision.errata.collect import MARKS
from ai.training.parallel.revision.errata.open.letters import Transfers, align
from ai.training.parallel.revision.errata.open.streams import trigger
from ai.training.parallel.revision.errata.run import Evidence, empty

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.errata.collect import Mention
    from ai.training.parallel.revision.errata.open.letters import (
        Interval,
        Inventory,
        Support,
    )
    from ai.training.parallel.revision.errata.open.streams import Cut

type Query = tuple[Row, str]
type Rank = tuple[int, ...]


class Choice(NamedTuple):
    """Counts available independently of the current unfinished book."""

    word: str
    cost: int
    total: int
    toward: Support
    away: Support
    literal: bool
    inverse: bool


class Origin(NamedTuple):
    """Locate a quoted word uniquely in the earlier text."""

    word: str
    row: int
    at: int


class Book:
    """Advance the body only when a paragraph has been fully observed."""

    def __init__(self) -> None:
        """Begin with no prior positions or examples."""
        self.counts: Counter[str] = Counter()
        self.text = bytearray()
        self.unknown: set[str] = set()
        self.prior: dict[Query, Row] = {}
        self.anchors: dict[Query, Origin] = {}

        self.remaining = 0
        self.notes: set[str] = set()

    def record(self, lines: Iterable[bytes], earlier: Inventory) -> None:
        """Keep visible words outside triggered blocks with the row breaks intact."""
        new: Counter[str] = Counter()
        for line in lines:
            if trigger(line):
                self.remaining = 75
            if self.remaining:
                self.remaining -= 1
                self.notes.update(line.decode().split())
                continue
            new.update(line.decode().split())
            self.text.extend(b" " + line + b" \n")
        self.counts.update(new)
        self.unknown.update(w for w in new if w not in earlier.freq and w.isalpha())

    def notice(self, cut: Cut, tail: Row) -> None:
        """Keep the last short prior notice with the same phrase and mark."""
        if len(tail) >= 2 and tail[0].isalpha() and tail[1] in MARKS:
            key = (cut.bridge, cut.quote)
            if len(tail) <= 64:
                self.prior[key] = tail
            if self.counts[tail[0]] == 1:
                i = self.text.index(b" " + tail[0].encode() + b" ")
                self.anchors[key] = Origin(tail[0], cut.row, i)


def advance(
    lines: list[bytes], events: list[Cut], earlier: Inventory
) -> Iterator[tuple[Cut, Book]]:
    """Expose a completed notice only after every opening in its paragraph."""
    book = Book()
    start = 0
    for row, group in groupby(events, key=lambda c: c.row):
        book.record(lines[start:row], earlier)
        start = row
        pending = list(group)
        for c in pending:
            yield c, book
        complete = lines[row].decode().split()
        for c in pending:
            book.notice(c, tuple(complete[c.stop : c.stop + 65]))


class Forecast(NamedTuple):
    """One answer per control, plus the visible evidence needed to audit it."""

    answers: dict[str, str]
    scope: int
    direction: int
    all_choices: int
    in_book: int
    local_nearest: int
    origin: Origin | None


class Pool(NamedTuple):
    """Best candidates by spelling alone and with prior changes."""

    answers: dict[str, str]
    size: int
    local: int
    nearest: list[str]
    learned: list[str]


def from_origin(
    text: bytearray, choices: list[str], previous: Origin, *, following: bool
) -> str:
    """Choose the first candidate encountered in a walk from a known position."""
    best = ""
    limit = len(text) if following else -1
    for word in choices:
        cell = b" " + word.encode() + b" "
        if following:
            offset = text.find(cell, previous.at + 1, limit + len(cell) - 1)
        else:
            offset = text.rfind(cell, limit + 1, previous.at + 1)
        if offset != -1:
            best = word
            limit = offset
    return best


class Writer:
    """Rank same-book spellings and transformations witnessed in earlier books."""

    def __init__(self, earlier: Inventory, examples: Iterable[Mention]) -> None:
        """Orient changes by the evidence outside the earlier notices."""
        data = list(examples)
        self.lexicon = earlier
        self.evidence = Evidence(data)
        self.to_body, self.from_body = Transfers.directed(data)
        self.words = lru_cache(maxsize=180)(self.supply)
        self.replay: dict[tuple[str, Row], Counter[str]] = defaultdict(Counter)
        targets: dict[Row, Counter[str]] = defaultdict(Counter)
        for q in data:
            self.replay[(q.x, q.bridge)][q.y] += 1
            targets[q.bridge][q.y] += 1
        self.typical = {
            phrase: min(counts, key=lambda w, f=counts: (-f[w], w))
            for phrase, counts in targets.items()
        }

    def facts(self, x: str, y: str, cell: Interval) -> Choice:
        """Measure support for an alignment in either direction."""
        return Choice(
            y,
            cell.width(),
            self.lexicon.freq.get(y, 0),
            self.to_body.support(cell),
            self.from_body.support(cell),
            (x, y) in self.to_body.seen,
            (x, y) in self.from_body.seen,
        )

    def supply(self, x: str) -> dict[str, Choice]:
        """Give the same Mass access to the same candidate words in every book."""
        known = self.lexicon.nearby(x)
        for table in (self.to_body, self.from_body):
            known.update(table.novel(x, known))
        return {w: self.facts(x, w, c) for w, c in known.items()}

    def bridge(self, phrase: Row) -> tuple[int, int]:
        """Make a prediction from earlier books and flag strong evidence."""
        a, b = map(len, self.evidence.full.get(phrase, empty()))
        direction = self.evidence.predict(phrase)["closest"]
        strong = (
            max(a, b) >= 2
            and max(a, b) >= 4 * min(a, b)
            and all(x.isalpha() for x in phrase)
        )
        return direction if strong else 0, direction

    @staticmethod
    def rankings(c: Choice, n: int) -> dict[str, Rank]:
        """Test literal transfer, frequency, spelling distance and flank support."""
        popularity = (n, c.total)
        near = (-c.cost,)
        present = (n > 0, n > 0 or c.total > 0)
        away = (n == 0, c.total == 0)
        result: dict[str, Rank] = {
            "near": (*near, n > 0, *popularity),
            "common": present + popularity,
            "simple": present + near + popularity,
            "exact": (*present, c.literal, *near, *popularity),
            "learned": (*present, c.literal, *near, *c.toward, *popularity),
            "letters": present + near + c.toward + popularity,
            "raw": present + near + (c.toward[-1],) + popularity,
            "backwards": present + near + c.away + popularity,
            "inverse": (n == 0, c.inverse, *near, *c.away, *away, -c.total),
            "unseen": away + near + c.away,
        }
        if n:
            result["book"] = near + popularity
        if c.total:
            result["earlier"] = (*near, c.total)
            result["global"] = (c.total,)
        if not c.total and not n:
            result["create"] = near + c.toward
        return result

    def pool(self, x: str, book: Book) -> Pool:
        """Keep the lexical winners before asking about their book positions."""
        known = self.words(x)
        local = {
            w: self.facts(x, w, cell)
            for w in book.unknown
            if w not in known and (cell := align(x, w)) is not None
        }
        answers: dict[str, str] = {"copy": x}
        top: dict[str, Rank] = {}
        in_book = 0
        tied: list[str] = []
        costly: list[str] = []
        cheap: list[str] = []
        for inventory in (known, local):
            for y, c in inventory.items():
                n = book.counts[y]
                in_book += n > 0
                if n:
                    (cheap if c.cost == 1 else costly).append(y)
                for name, rank in self.rankings(c, n).items():
                    old = top.get(name, ())
                    if name == "learned" and n:
                        if rank[:-2] > old[:-2]:
                            tied = [y]
                        elif rank[:-2] == old[:-2]:
                            tied.append(y)
                    if rank > old or (rank == old and y < answers[name]):
                        answers[name] = y
                        top[name] = rank
        return Pool(answers, len(known) + len(local), in_book, cheap or costly, tied)

    def predict(self, cut: Cut, book: Book, order: int) -> Forecast:
        """Receive only the earlier body and the Masses before the open position."""
        x, phrase = cut.word, cut.bridge
        pool = self.pool(x, book)
        answers = pool.answers
        scope, direction = self.bridge(phrase)
        prior = self.replay.get((x, phrase))
        answers["typical"] = self.typical.get(phrase, "")
        if prior:
            answers["repeat"] = min(prior, key=lambda w: (-prior[w], w))
        for name in (
            "near",
            "common",
            "simple",
            "exact",
            "learned",
            "letters",
            "raw",
            "backwards",
            "inverse",
            "unseen",
            "book",
            "earlier",
            "global",
            "create",
            "repeat",
        ):
            answers.setdefault(name, "")
        answers["directed"] = (
            answers["inverse"] if direction == 1 else answers["learned"]
        )
        answers["opposite"] = (
            answers["learned"] if direction == 1 else answers["inverse"]
        )
        local_nearest = pool.nearest
        origin = book.anchors.get((phrase, cut.quote))
        answers["joint"] = answers["directed"]
        if origin is not None and len(pool.learned) > 1 and order and scope == 2:
            answers["joint"] = (
                from_origin(book.text, pool.learned, origin, following=order > 0)
                or answers["directed"]
            )
        for name, step, start in (
            ("ordered", order, origin),
            ("reversed", -order, origin),
            ("first", 1, Origin("", -1, -1)),
            ("last", -1, Origin("", -1, len(book.text))),
        ):
            picked = ""
            if (
                len(local_nearest) > 1
                and origin is not None
                and start is not None
                and step
                and scope == 2
            ):
                picked = from_origin(
                    book.text, local_nearest, start, following=step > 0
                )
            answers[name] = picked or answers["simple"]
        old = book.prior.get((phrase, cut.quote), ())
        answers["prior"] = old[0] if old else ""
        return Forecast(
            answers,
            scope,
            direction,
            pool.size,
            pool.local,
            len(local_nearest),
            origin,
        )
