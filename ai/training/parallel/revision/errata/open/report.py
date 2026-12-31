"""Count exact continuations and paired disagreements without reusing book evidence."""

from __future__ import annotations

import argparse
from collections import Counter
from statistics import median
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.open.run import results

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Sequence

    from ai.training.parallel.revision.errata.open.run import Result


class Comparison(NamedTuple):
    """Raw case wins and book wins are paired against the specified control."""

    right: int
    writers: int
    predictions: int
    mean: float
    gained: int
    lost: int
    books_won: int
    books_lost: int
    without_one: tuple[int, int]


def word(q: Result, name: str) -> bool:
    """Count empty answers as failures, even before a paragraph boundary."""
    return bool(q.answers[name]) and q.answers[name] == q.target


def whole(q: Result, name: str) -> bool:
    """Require a nonempty, exact ending, including punctuation and the boundary."""
    tail = q.endings[name]
    return bool(tail) and len(tail) == q.length and tail == q.suffix


def three(q: Result, name: str) -> bool:
    """Count just the first three alphabetic tokens of an extended continuation."""
    return (
        len(q.words) == 3 and [w for w in q.endings[name] if w.isalpha()][:3] == q.words
    )


def several(q: Result) -> bool:
    """Ask if the true ending contains at least two distinct alphabetic words."""
    if len(set(q.words)) >= 2:
        return True
    suffix = q.suffix
    if q.length > len(suffix):
        line = (DEST / "parts" / q.name).read_bytes().splitlines()[q.row]
        suffix = line.decode().split()[q.stop :]
    return len({w for w in suffix if w.isalpha()}) >= 2


def compare(
    data: Sequence[Result],
    name: str,
    control: str,
    scoring: Callable[[Result, str], bool] = word,
) -> Comparison:
    """Include books with zero hits in the equal-book mean."""
    books = Counter(q.name for q in data)
    solved: Counter[str] = Counter()
    margins: Counter[str] = Counter()
    gains = losses = attempted = 0
    for q in data:
        right = scoring(q, name)
        delta = int(right) - int(scoring(q, control))
        solved[q.name] += int(right)
        margins[q.name] += delta
        gains += delta > 0
        losses += delta < 0
        attempted += bool(q.answers[name] if scoring is word else q.endings[name])
    mean = sum(solved[b] / n for b, n in books.items()) / len(books)
    rest = [gains - losses - m for m in margins.values()]
    return Comparison(
        solved.total(),
        sum(n > 0 for n in solved.values()),
        attempted,
        mean,
        gains,
        losses,
        sum(n > 0 for n in margins.values()),
        sum(n < 0 for n in margins.values()),
        (min(rest), max(rest)),
    )


def distinct(rows: Sequence[Result]) -> list[Result]:
    """Keep the first occurrence per new unordered pair of differing words."""
    choices: dict[frozenset[str], Result] = {}
    for q in rows:
        if q.known or q.prior or not q.target.isalpha() or q.target == q.x:
            continue
        choices.setdefault(frozenset((q.target, q.x)), q)
    return list(choices.values())


def groups(rows: list[Result]) -> Iterator[tuple[str, list[Result]]]:
    """Eligibility through 'anchored' uses just the visible prefix."""
    main = [q for q in rows if q.scope]
    yield "all", rows
    yield "main", main
    yield "weak", [q for q in rows if not q.scope]
    yield "first", [q for q in main if q.scope == 1]
    yield "second", [q for q in main if q.scope == 2]
    yield (
        "anchored",
        [q for q in main if q.scope == 2 and q.minimum > 1 and q.origin >= 0],
    )
    yield "known", [q for q in main if q.known]
    yield (
        "new",
        [q for q in main if not q.known and q.target.isalpha() and q.target != q.x],
    )
    yield "distinct", distinct(main)
    yield "distinct-first", [q for q in distinct(main) if q.scope == 1]
    yield "distinct-second", [q for q in distinct(main) if q.scope == 2]
    yield "body", [q for q in main if q.present]
    yield "absent", [q for q in main if not q.present]
    yield "fresh", [q for q in main if q.fresh]
    yield "fresh-all", [q for q in rows if q.fresh]


def summary(rows: Sequence[Result]) -> None:
    """Describe the actual targets after the forecast, and possible coverage."""
    print(
        "count",
        len(rows),
        "books",
        len({q.name for q in rows}),
        "alpha",
        sum(q.target.isalpha() for q in rows),
        "ends",
        sum(not q.target for q in rows),
        "copy",
        sum(q.target == q.x for q in rows),
        "closed",
        sum(q.closed for q in rows),
        "aligned",
        sum(q.cost > 0 for q in rows),
        "possible",
        sum(q.possible for q in rows),
        "visible",
        sum(q.present for q in rows),
        "earlier",
        sum(q.attested for q in rows),
        "fresh",
        sum(q.fresh for q in rows),
        "median choices",
        median(q.size for q in rows),
        "median local",
        median(q.local for q in rows),
    )


def table(
    rows: Sequence[Result],
    scoring: Callable[[Result, str], bool] = word,
    control: str = "simple",
) -> None:
    """Compare each writer with the same reference and the same openings."""
    print(
        "writer",
        "hits",
        "books_with_hits",
        "guesses",
        "book_mean",
        "wins",
        "losses",
        "books_won",
        "books_lost",
        "range_without_one_book",
        "vs",
        control,
        sep="\t",
    )
    for name in sorted(rows[0].answers if scoring is word else rows[0].endings):
        s = compare(rows, name, control, scoring)
        print(
            name,
            s.right,
            s.writers,
            s.predictions,
            round(s.mean, 6),
            s.gained,
            s.lost,
            s.books_won,
            s.books_lost,
            s.without_one,
            sep="\t",
        )


def report(split: str) -> None:
    """Keep the later half, development and test books separate."""
    rows = list(results(split))
    for label, sample in groups(rows):
        print(split, label)
        if not sample:
            print("no openings")
            continue
        summary(sample)
        table(sample)
        if label == "anchored":
            print("walk vs reversed", compare(sample, "ordered", "reversed"))
        if label not in {"main", "all"}:
            continue
        if label == "main":
            print(
                "phrases",
                Counter((q.direction, q.bridge) for q in sample).most_common(),
            )
        for name, selection in (
            ("whole", sample),
            ("several", [q for q in sample if several(q)]),
            ("moved", [q for q in sample if q.at >= 0]),
            ("three", [q for q in sample if len(q.words) == 3]),
            ("moved-three", [q for q in sample if q.at >= 0 and len(q.words) == 3]),
        ):
            print(split, label, name)
            if selection:
                summary(selection)
                table(selection, three if name.endswith("three") else whole, "change")
            else:
                print("no openings")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("pilot", "check", "dev", "test"))
    for split_name in parser.parse_args().splits:
        report(split_name)
