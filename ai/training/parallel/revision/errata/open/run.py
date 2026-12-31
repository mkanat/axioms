"""Write predictions before labeling the unseen continuation of each PG-19 notice."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.revision.errata.collect import MARKS, read
from ai.training.parallel.revision.errata.open.letters import Inventory, align
from ai.training.parallel.revision.errata.open.order import NOTES, PAIRS, order
from ai.training.parallel.revision.errata.open.passage import finish
from ai.training.parallel.revision.errata.open.streams import WORK, documents, ids
from ai.training.parallel.revision.errata.open.writer import Writer, advance

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.revision.errata.open.streams import Document

type Pair = frozenset[str]


class History(NamedTuple):
    """These sets are only for labeling, never for choosing words."""

    pairs: set[Pair]
    notes: set[str]

    @classmethod
    def load(cls) -> History:
        """Include both earlier searches and the notes excluded from word counts."""
        return cls(
            {
                frozenset(line.split("\t"))
                for line in PAIRS.read_text(encoding="utf-8").splitlines()
            },
            set(NOTES.read_text(encoding="utf-8").splitlines()),
        )


@dataclass(frozen=True)
class Result:
    """Scores can be recomputed from these rows without copying passages into Git."""

    name: str
    row: int
    stop: int
    x: str
    bridge: str
    scope: int
    direction: int
    size: int
    local: int
    minimum: int
    origin: int
    anchor_row: int
    answers: dict[str, str]
    endings: dict[str, list[str]]
    passage: list[int]
    at: int
    target: str
    words: list[str]
    suffix: list[str]
    length: int
    closed: bool
    known: bool
    prior: bool
    present: bool
    attested: bool
    fresh: bool
    possible: bool
    cost: int


def continue_book(
    writer: Writer,
    step: int,
    history: History,
    document: Document,
) -> Iterator[Result]:
    """Withhold the continuation until every method has proposed an answer."""
    opened: dict[Pair, tuple[int, int]] = {}
    for c, book in advance(document.lines, document.events, writer.lexicon):
        forecast = writer.predict(c, book, step)
        completion = finish(book, c, forecast.answers["joint"])

        row = document.lines[c.row].decode().split()
        tail = row[c.stop :]
        y = tail[0] if tail else ""
        closed = len(tail) >= 2 and tail[1] in MARKS and y.isalpha()
        pair = frozenset((c.word, y))
        prior = pair in opened and opened[pair] <= (c.row, c.stop)
        if closed:
            opened.setdefault(pair, (c.row, c.stop + 2))
        present = y in book.counts
        attested = y in writer.lexicon.freq
        fresh = (
            y.isalpha()
            and not present
            and not attested
            and y not in history.notes
            and y not in book.notes
            and y not in row[: c.stop]
        )
        cell = align(c.word, y) if y.isalpha() else None
        possible = cell is not None and (present or y in writer.words(c.word))
        anchor = forecast.origin
        yield Result(
            document.name,
            c.row,
            c.stop,
            c.word,
            " ".join(c.bridge),
            forecast.scope,
            forecast.direction,
            forecast.all_choices,
            forecast.in_book,
            forecast.local_nearest,
            anchor.at if anchor else -1,
            anchor.row if anchor else -1,
            forecast.answers,
            {name: list(r) for name, r in completion.answers.items()},
            list(completion.proposal) if completion.proposal else [],
            completion.at if completion.at is not None else -1,
            y,
            [w for w in tail if w.isalpha()][:3],
            tail[:128],
            len(tail),
            closed,
            pair in history.pairs,
            prior,
            present,
            attested,
            fresh,
            possible,
            cell.width() if cell else 0,
        )


def results(split: str) -> Iterator[Result]:
    """Read recorded answers and labels in book order."""
    with (WORK / f"{split}.jsonl").open(encoding="utf-8") as rows:
        for line in rows:
            yield Result(**json.loads(line))


def save(writer: Writer, step: int, history: History, split: str) -> None:
    """Keep every opening, including ones immediately before a paragraph end."""
    cases = books = 0
    sample = ids("learn")[:250] if split == "pilot" else ids(split)
    with (WORK / f"{split}.jsonl").open("w", encoding="utf-8") as out:
        for document in documents(sample):
            books += 1
            for q in continue_book(writer, step, history, document):
                print(json.dumps(asdict(q), sort_keys=True), file=out)
                cases += 1
            if books % 250 == 0:
                print(books, cases, flush=True)
    print(split, len(sample), "books", books, "with cases", cases, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("pilot", "check", "dev", "test"))
    steps = order(show=True)
    stream = Writer(Inventory.load(), read("learn"))
    labels = History.load()
    print("Earlier alphabetic vocabulary", len(stream.lexicon.freq), flush=True)
    for part in parser.parse_args().splits:
        save(stream, steps, labels, part)
