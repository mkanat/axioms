"""Restrict the rows contributing evidence to a shared article, paragraph or span."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.jumped import CANDIDATES, ORIGINS
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Columns = list[Counter[str]]
LATER = len(ORIGINS)
TWO = LATER + 1
BY_WORD: dict[str, list[tuple[int, int]]] = defaultdict(list)
for column, (delta, origin) in enumerate(ORIGINS):
    BY_WORD[origin].append((column, delta))


def selected(pages: Articles) -> Iterator[list[str]]:
    """Visit each article once if it contains at least one occurrence of jumped."""
    numbers: set[int] = set()
    for part in shards():
        table = Index(part.directory)
        for p in table.witnesses(table.encode(["jumped"]), 1):
            row = part.global_row(table.row(p))
            numbers.add(pages.by_row(row).number)
        del table
    for i in sorted(numbers):
        yield pages.paragraphs(pages.at(i))


def spans(row: list[str]) -> Iterator[list[str]]:
    """Cut immediately after each literal period, preserving any last fragment."""
    start = 0
    for i, w in enumerate(row, 1):
        if w == ".":
            yield row[start:i]
            start = i
    if start < len(row):
        yield row[start:]


def observe(counts: Columns, row: list[str]) -> None:
    """Count separate displacements. For the nearer 'the' keep two extra columns."""
    first = len(row)
    for j, origin in enumerate(row):
        if origin == "jumped":
            first = min(first, j)
        for k, d in BY_WORD.get(origin, ()):
            i = j - d
            if 0 <= i < len(row) and row[i].isalpha():
                w = row[i]
                counts[k][w] += 1
                if k == 1 and first < j:
                    counts[LATER][w] += 1
                    if j >= 2 and row[j - 2] == "jumped":
                        counts[TWO][w] += 1


def collect(pages: Iterable[list[str]]) -> tuple[dict[str, Columns], Counter[str]]:
    """Keep each pair in its row while changing which rows can contribute."""
    totals: dict[str, Columns] = {
        key: [Counter() for _ in range(TWO + 1)]
        for key in ("article", "paragraph", "period")
    }
    size: Counter[str] = Counter()
    for paragraphs in pages:
        size["pages"] += 1
        size["article"] += len(paragraphs)
        for text in paragraphs:
            row = text.casefold().split()
            observe(totals["article"], row)
            if "jumped" in row:
                size["paragraph"] += 1
                observe(totals["paragraph"], row)
                for span in spans(row):
                    if "jumped" in span:
                        size["period"] += 1
                        observe(totals["period"], span)
    return totals, size


def survivors(counts: Columns, the: int) -> Iterator[set[str]]:
    """Intersect in the original order, changing only which 'the' is eligible."""
    remaining = set(counts[0])
    yield remaining
    for k in range(1, len(ORIGINS)):
        remaining = remaining.intersection(counts[the if k == 1 else k])
        yield remaining


if __name__ == "__main__":
    observations, rows = collect(selected(Articles("train")))
    print(rows)
    for label, columns in observations.items():
        print(label)
        for word in CANDIDATES:
            print(word, *(c[word] for c in columns))
        for name, index in (("any", 1), ("later", LATER), ("two", TWO)):
            sets = list(survivors(columns, index))
            print(name, *(len(s) for s in sets))
            print([sorted(s.intersection(CANDIDATES)) for s in sets])
            print(sorted(sets[-1]))
