"""Set aside likely reference works in the raw book collection before learning."""

from __future__ import annotations

import re
from importlib import import_module
from typing import TYPE_CHECKING

from ai.training.bridges.tables import PG
from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.bridges.tables import Books
    from ai.training.completion.index import Index

OUT = ROOT / "lexicon" / "opposites"
BOOKS = OUT / "excluded.tsv"
PATTERN = re.compile(
    r"dictionar|thesaur|lexic|glossar|vocabular|synonym|antonym|cyclop|spelling|"
    r"gramma|etymol|concordance|rhyming|abbrevia|definiti|\bword|phras|language",
    re.IGNORECASE,
)


def titles() -> dict[str, str]:
    """Read identification metadata only from the verified PG-19 archives."""
    source = ROOT / "raw" / "pg19" / "train*.parquet"
    query = "SELECT url, short_book_title FROM read_parquet(?)"
    result: dict[str, str] = {}
    db = import_module("duckdb")
    with db.connect(config={"threads": 1}) as connection:
        for url, raw in connection.execute(query, [str(source)]).fetchall():
            if not isinstance(url, str) or not isinstance(raw, str):
                raise TypeError("Expected a book ID and title")
            book = "pg" + str(int(url.rsplit("/", 1)[1]))
            title = " ".join(raw.split())
            if result.setdefault(book, title) != title:
                raise ValueError("Conflicting titles")
    return result


def screen() -> None:
    """Separate entire books by title before examining their rows for signs."""
    data = titles()
    OUT.mkdir(exist_ok=True, parents=True)
    docs = total = excluded = tokens = 0
    with (PG / "books.tsv").open() as source, BOOKS.open("w") as f:
        for line in source:
            split, book, _, n, _ = line.split()
            if split != "train":
                continue
            docs += 1
            total += int(n)
            if PATTERN.search(data[book]):
                excluded += 1
                tokens += int(n)
                print(book, n, data[book], sep="\t", file=f)
    print("excluded books and tokens", excluded, tokens)
    print("retained books and tokens", docs - excluded, total - tokens)


def excluded_books() -> set[str]:
    """Use exact Gutenberg IDs."""
    return {row.split()[0] for row in BOOKS.read_text().splitlines()}


def permitted(ids: Sequence[str]) -> list[bool]:
    """Convert the title screen into one eligibility bit per book."""
    skip = excluded_books()
    if not skip or not skip.issubset(ids):
        raise ValueError("Wrong screen")
    return [book not in skip for book in ids]


def frequencies(index: Index, whole: Books) -> list[int]:
    """Subtract positions in every excluded book, preserving the shared token IDs."""
    counts = [index.frequency(i) for i in range(len(index.words))]
    active = permitted(whole.ids)
    for j, keep in enumerate(active):
        if not keep:
            for token in index.text[whole.starts[j] : whole.starts[j + 1]]:
                if token:
                    counts[token] -= 1
    if min(counts) < 0:
        raise ValueError("Inconsistent book frequencies")
    return counts


if __name__ == "__main__":
    screen()
