"""Learn positions from the first 14,300 books and ask which form occurs later."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.align import anchors
from ai.training.parallel.revision.errata.collect import read
from ai.training.parallel.revision.errata.frequency import counts

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.errata.collect import Mention

type Support = tuple[set[str], set[str]]
type Cell = tuple[int, str]


def empty() -> Support:
    """Reserve two sets of books for each observed position."""
    return set(), set()


def offsets(text: Row) -> set[Cell]:
    """Leave a place for the quote between each end and its origin."""
    return {(i + 2, w) for i, w in enumerate(text)} | {
        (i - len(text) - 1, w) for i, w in enumerate(text)
    }


def compare(a: int, b: int) -> int:
    """Return 1 for the first candidate, 2 for the second and 0 for a tie."""
    if a == b:
        return 0
    return 1 if a > b else 2


def outcome(cell: Support) -> int:
    """Each book votes once on each side."""
    return compare(len(cell[0]), len(cell[1]))


class Evidence:
    """Look up only the first books' training evidence."""

    def __init__(self, learning: Iterable[Mention]) -> None:
        """Retain distinct books by intervening phrase, position and Mass."""
        self.full: dict[Row, Support] = defaultdict(empty)
        self.positions: dict[Cell, Support] = defaultdict(empty)
        self.words: dict[str, Support] = defaultdict(empty)
        self.related: dict[str, set[Row]] = defaultdict(set)
        self.seen: set[frozenset[str]] = set()
        self.predictions: dict[Row, dict[str, int]] = {}
        for row in learning:
            self.seen.add(frozenset((row.x, row.y)))
            if row.seen not in {1, 2}:
                continue
            i = row.seen - 1
            self.full[row.bridge][i].add(row.book)
            for cell in offsets(row.bridge):
                self.positions[cell][i].add(row.book)
            for x in row.bridge:
                self.words[x][i].add(row.book)
                self.related[x].add(row.bridge)

    def closest(self, text: Row) -> Support:
        """Retain every best complete alignment with a shared word."""
        pos = offsets(text)
        best: tuple[int, ...] = ()
        tally = empty()
        for row in set().union(*(self.related.get(x, set()) for x in text)):
            rank = (
                len(pos & offsets(row)),
                len(anchors(row, text)),
                -abs(len(row) - len(text)),
            )
            if rank > best:
                best = rank
                tally = empty()
            if rank == best:
                for side in range(2):
                    tally[side].update(self.full[row][side])
        return tally

    def predict(self, phrase: Row) -> dict[str, int]:
        """No other part of the new record enters the positional choices."""
        if phrase in self.predictions:
            return self.predictions[phrase]
        positions = [self.positions.get(key, empty()) for key in offsets(phrase)]
        pooled = [self.words.get(x, empty()) for x in set(phrase)]
        result = {
            "first": 1,
            "last": 2,
            "whole": outcome(self.full.get(phrase, empty())),
            "signed": compare(
                sum(len(a) for a, _ in positions), sum(len(b) for _, b in positions)
            ),
            "bag": compare(
                sum(len(a) for a, _ in pooled), sum(len(b) for _, b in pooled)
            ),
            "closest": outcome(self.closest(phrase)),
        }
        self.predictions[phrase] = result
        return result


class Trial(NamedTuple):
    """Answers and reference occurrences in other paragraphs."""

    given: Mention
    guesses: dict[str, int]
    low: int
    high: int
    seen: bool


def unique(rows: Sequence[Trial]) -> list[Trial]:
    """Count each new ordered pair once in each bridging phrase."""
    found: dict[tuple[str, str, Row], Trial] = {}
    for trial in rows:
        q = trial.given
        if not trial.seen:
            found.setdefault((q.x, q.y, q.bridge), trial)
    return list(found.values())


def score(label: str, rows: Sequence[Trial]) -> None:
    """Give half credit on a tie and average separately over books and cases."""
    n = len(rows)
    if not n:
        print(label, "empty")
        return
    freq = Counter(q.given.book for q in rows)
    num = Counter(q.given.seen for q in rows)
    print(label, n, "books", len(freq), "first", num[1], "second", num[2])
    for method in rows[0].guesses:
        hits: Counter[int] = Counter()
        by_book: Counter[str] = Counter()
        unique_hit = unique_wrong = 0
        for q in rows:
            side = q.guesses[method]
            actual = q.given.seen
            value = 1 if not side else 2 * int(side == actual)
            hits[actual] += value
            by_book[q.given.book] += value
            unique_hit += value == 2
            unique_wrong += value == 0
        mean = sum(by_book[k] / (2 * v) for k, v in freq.items()) / len(freq)
        print(
            method,
            unique_hit,
            "hits",
            unique_wrong,
            "wrong",
            n - unique_hit - unique_wrong,
            "ties",
            hits.total() / 2,
            "credit",
            hits[1] / 2,
            hits[2] / 2,
            "book",
            round(mean, 5),
        )


def evaluate(*, examples: bool) -> None:
    """Check both the macro and the pooled readings of the same split."""
    learned = Evidence(read("learn"))
    later = [q for q in read("check") if q.seen in {1, 2}]
    frequencies = counts({w for q in later for w in (q.x, q.y)})
    trials = []
    for q in later:
        a, b = frequencies[q.x], frequencies[q.y]
        decisions = {**learned.predict(q.bridge), "frequent": compare(a, b)}
        known = frozenset((q.x, q.y)) in learned.seen
        trials.append(Trial(q, decisions, min(a, b), max(a, b), known))
        if examples:
            print(q, decisions, a, b)
    less = unique(trials)
    print(
        "First half",
        len(learned.full),
        "phrases",
        len(learned.positions),
        "positions",
        len(learned.seen),
        "distinct pairs",
    )
    print(
        "Repeated",
        sum(t.seen for t in trials),
        "novel occurrences",
        sum(not t.seen for t in trials),
    )
    score("all", trials)
    score("distinct", less)
    score("unseen phrase", [t for t in less if t.given.bridge not in learned.full])
    score("familiar", [t for t in less if t.low >= 50])
    score("balanced", [t for t in less if t.low >= 50 and t.high <= 2 * t.low])
    score("both absent", [t for t in less if t.high == 0])
    for x in ("from", "to"):
        score(f"changed {x}", [t for t in less if t.given.bridge == ("changed", x)])
        print(x, list(map(len, learned.full[("changed", x)])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", action="store_true")
    evaluate(examples=parser.parse_args().examples)
