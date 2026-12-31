"""Check how many possible Pair endings are new even after retaining only words."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.continuation.run import WIDTH

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.continuation.matrix import Row


def rows(path: Path) -> Iterator[Row]:
    """Keep sentence boundaries and punctuation from the prepared split."""
    with path.open(encoding="utf-8") as source:
        for line in source:
            yield tuple(line.casefold().split())


def words(row: Row) -> Row:
    """Apply the same alphabetic test to case-folded training and reference tokens."""
    return tuple(token for token in row if token.isalpha())


def triples(row: Row) -> Iterator[tuple[int, Row]]:
    """Measure each triple's first token back from End, counting punctuation."""
    for i in range(len(row) - 2):
        yield len(row) - i, row[i : i + 3]


class Case(NamedTuple):
    """One reference ending absent as a literal suffix of every training row."""

    number: int
    answered: bool
    witnesses: tuple[int, ...]
    new_end: bool
    new_span: bool


def audit(training: Iterable[Row], references: Iterable[Row]) -> Iterator[Case]:
    """Look for exact signed witnesses and two kinds of prior word sequences."""
    paths = {
        i: row[WIDTH - 1 :]
        for i, row in enumerate(references)
        if any(token.isalpha() for token in row[WIDTH:])
    }
    unseen = {path[1:] for path in paths.values()}
    needed = {key for path in paths.values() for key in triples(path)}
    new_end = {words(tail) for tail in unseen}
    new_span = new_end.copy()
    prefixes = {seq[:k] for seq in new_span for k in range(1, len(seq) + 1)}
    vocabulary: set[str] = set()
    found: dict[tuple[int, Row], int] = {}
    for i, row in enumerate(training):
        vocabulary.update(row)
        for key in triples(row):
            if key in needed:
                found.setdefault(key, i)
        unseen.difference_update(row[j:] for j in range(len(row)))

        # Never cross a training row. Stop when no requested sequence can extend.
        terms = words(row)
        for j in range(len(terms)):
            new_end.discard(terms[j:])
            for k in range(j + 1, len(terms) + 1):
                span = terms[j:k]
                if span not in prefixes:
                    break
                new_span.discard(span)

    for i, path in paths.items():
        if path[1:] not in unseen:
            continue
        seq = words(path[1:])
        # Pair's last witness already contains any ending of up to three tokens.
        witnesses = ()
        if len(path) > 4 and all(key in found for key in triples(path)):
            witnesses = tuple(found[key] for key in triples(path))
        yield Case(i, path[0] in vocabulary, witnesses, seq in new_end, seq in new_span)


def report(name: str) -> None:
    """Report all requests, answered requests and possible paths in each subset."""
    root = Path("tmp/symbols") / name
    cases = list(audit(rows(root / "train.txt"), rows(root / "test.txt")))
    print("corpus", "novelty test", "all", "answered", "possible", sep="\t")
    for label, group in (
        ("literal", cases),
        ("word ending", [c for c in cases if c.new_end]),
        ("word sequence", [c for c in cases if c.new_span]),
    ):
        possible = [c for c in group if c.witnesses]
        print(
            name,
            label,
            len(group),
            sum(c.answered for c in group),
            len(possible),
            sep="\t",
        )
    for case in cases:
        if case.witnesses:
            print(
                "  test row",
                case.number,
                "training rows",
                *case.witnesses,
                "new ending",
                case.new_end,
                "new sequence",
                case.new_span,
            )


if __name__ == "__main__":
    for corpus in ("brown", "books"):
        report(corpus)
