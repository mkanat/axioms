"""Rebuild the evidence in the first 7,150 books and check order in the next 7,150."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import MARKS, notes, read
from ai.training.parallel.revision.errata.open.letters import Inventory
from ai.training.parallel.revision.errata.open.position import choose, local
from ai.training.parallel.revision.errata.open.streams import cuts, documents, ids
from ai.training.parallel.revision.errata.open.writer import Writer, advance

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.parallel.revision.errata.open.streams import Cut
    from ai.training.parallel.revision.errata.open.writer import Book


class Evidence(NamedTuple):
    """Keep earlier pairs for post hoc reporting, separate from the writer."""

    writer: Writer
    step: int
    known: set[frozenset[str]]


def movement(rows: list[bytes], writer: Writer, pairs: set[frozenset[str]]) -> int:
    """Vote once per earlier book and add closed pairs to the novelty check."""
    steps = 0
    openings = list(cuts(rows))
    for c, book in advance(rows, openings, writer.lexicon):
        tail = rows[c.row].decode().split()[c.stop : c.stop + 2]
        if len(tail) < 2 or not tail[0].isalpha() or tail[1] not in MARKS:
            continue
        y = tail[0]
        if c.word != y:
            pairs.add(frozenset((c.word, y)))
        anchor = book.anchors.get((c.bridge, c.quote))
        if anchor is None or writer.bridge(c.bridge)[0] != 2 or book.counts[y] != 1:
            continue
        pos = book.text.index(b" " + y.encode() + b" ")
        steps += (pos > anchor.at) - (pos < anchor.at)
    return (steps > 0) - (steps < 0)


def train(books: list[str]) -> Evidence:
    """Discard every record outside the smaller learning split before counting."""
    permitted = set(books)
    entries = [q for q in read("learn") if q.book in permitted]
    writer = Writer(Inventory({}), entries)
    pairs = set(writer.evidence.seen)
    counts: Counter[bytes] = Counter()
    votes: Counter[int] = Counter()
    for i, name in enumerate(books, 1):
        rows = (DEST / "parts" / name).read_bytes().splitlines()
        blocked = notes(rows)
        for j, line in enumerate(rows):
            if j not in blocked:
                counts.update(line.split())
        votes[movement(rows, writer, pairs)] += 1
        if i % 1000 == 0:
            print("counted", i, flush=True)
    step = (votes[1] > votes[-1]) - (votes[-1] > votes[1])
    vocab = {word: n for k, n in counts.items() if (word := k.decode()).isalpha()}
    print(
        "learning",
        len(books),
        "tokens",
        counts.total(),
        "alphabetic forms",
        len(vocab),
        "quotes",
        len(entries),
        "known pairs",
        len(pairs),
        "book votes",
        sorted(votes.items()),
        flush=True,
    )
    del counts
    return Evidence(Writer(Inventory(vocab), entries), step, pairs)


def propose(model: Evidence, c: Cut, book: Book) -> dict[str, str]:
    """Use no part of the answer to qualify a new prefix."""
    origin = book.anchors.get((c.bridge, c.quote))
    if origin is None or model.writer.bridge(c.bridge)[0] != 2:
        return {}
    candidates = local(model.writer, book, c.word, origin.at)
    if len(candidates) < 2:
        return {}
    least = min(e.cost for e in candidates)
    return (
        choose(candidates, model.step)
        if sum(e.cost == least for e in candidates) > 1
        else {}
    )


class Check(NamedTuple):
    """Record all comparisons at a single cut."""

    name: str
    target: str
    repeated: bool
    answers: dict[str, str]


def evaluate(model: Evidence, books: list[str]) -> Iterator[Check]:
    """After predicting, screen the pair against the prior notes."""
    for name, lines, events in documents(books):
        previous: set[frozenset[str]] = set()
        for c, book in advance(lines, events, model.writer.lexicon):
            proposals = propose(model, c, book)
            tail = lines[c.row].decode().split()[c.stop : c.stop + 2]
            y = tail[0] if tail else ""
            pair = frozenset((c.word, y))
            if proposals:
                yield Check(name, y, pair in previous or pair in model.known, proposals)
            if len(tail) == 2 and tail[1] in MARKS and y.isalpha():
                previous.add(pair)


def show(rows: Sequence[Check]) -> None:
    """Use the same baselines, cases and signs throughout."""
    print(len(rows), "openings in", len({q.name for q in rows}), "books")
    if not rows:
        return
    for name in rows[0].answers:
        control = name.rsplit("-", 1)[0] + "-free"
        margin: Counter[str] = Counter()
        right = wins = losses = 0
        for q in rows:
            correct = int(q.answers[name] == q.target)
            delta = correct - int(q.answers[control] == q.target)
            right += correct
            wins += delta > 0
            losses += delta < 0
            margin[q.name] += delta
        print(
            name,
            right,
            "wins",
            wins,
            "losses",
            losses,
            "book wins",
            sum(n > 0 for n in margin.values()),
            "book losses",
            sum(n < 0 for n in margin.values()),
        )


if __name__ == "__main__":
    earlier = ids("learn")
    mid = len(earlier) // 2
    evidence = train(earlier[:mid])
    observations = list(evaluate(evidence, earlier[mid:]))
    show(observations)
    show([q for q in observations if not q.repeated])
