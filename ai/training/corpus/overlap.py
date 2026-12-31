"""Audit long exact passages in held-out PG-19 and NLTK books against PG-19 train."""

from __future__ import annotations

import argparse
import csv
import hashlib
import operator
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import ZipFile

from ai.training.corpus.pg19 import MANIFEST
from ai.training.corpus.prepare import BOOKS, DIGESTS, ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator

WIDTH = 16
WORD = re.compile(r"[^\W_]+")
type Span = tuple[int, int, int]  # held-out start, training start, length


def excluded(split: str) -> set[str]:
    """Read the broad PG-19 screen for dev or test without loading the corpus."""
    if split not in {"dev", "test"}:
        raise ValueError("Choose the PG-19 dev or test split.")
    path = Path(__file__).with_suffix(".tsv")
    seen: set[str] = set()
    flagged: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        part, doc, _, covered, longest = line.split("\t")
        if part == split:
            seen.add(doc)
            if int(covered) >= 1000 or int(longest) >= 256:
                flagged.add(doc)
    if len(seen) != (50 if split == "dev" else 100):
        raise ValueError(f"Incomplete PG-19 overlap report for {split}.")
    return flagged


@dataclass
class Book:
    """The title is for inspecting results only."""

    split: str
    doc: str
    title: str
    words: list[str]
    blanks: list[int] = field(default_factory=list)


def verify(path: Path, expected: str) -> None:
    """Read the same source revisions used by the preparation scripts."""
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected contents in {path}")


def pg19(split: str) -> Iterator[Book]:
    """Stream one verified shard at a time."""
    db = import_module("duckdb")
    for row in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, name = row.split()
        if not name.startswith(f"{split}-"):
            continue
        path = ROOT / "raw" / "pg19" / name
        verify(path, digest)
        print(name, file=sys.stderr, flush=True)
        with db.connect(config={"threads": 1, "memory_limit": "1800MB"}) as cursor:
            cursor.execute(
                "select url, short_book_title, text from read_parquet(?)", [str(path)]
            )
            while record := cursor.fetchone():
                url, title, text = record
                doc = "pg" + str(int(url.rsplit("/", 1)[1]))
                part = "dev" if split == "validation" else split
                yield Book(part, doc, title, WORD.findall(text.casefold()))


def nltk() -> Iterator[Book]:
    """Include the complete four NLTK holdouts, omitting their title lines."""
    path = ROOT / "raw" / "gutenberg.zip"
    verify(path, DIGESTS["gutenberg"])
    with ZipFile(path) as archive:
        for split in ("dev", "test"):
            for doc in BOOKS[split]:
                text = archive.read(f"gutenberg/{doc}.txt").decode("latin-1")
                title, body = text.split("\n", 1)
                yield Book(
                    f"books-{split}", doc, title.strip(), WORD.findall(body.casefold())
                )


def brown() -> Iterator[Book]:
    """Convert prepared Brown blank coordinates to normalized document positions."""
    path = ROOT / "brown"
    for split in ("dev", "test"):
        blanks: dict[int, int] = {}
        with (path / f"{split}.tsv").open(encoding="utf-8") as masks:
            for line in masks:
                _, row, slot, _ = line.split("\t")
                blanks[int(row)] = int(slot)
        docs: dict[str, Book] = {}
        with (
            (path / f"{split}.txt").open(encoding="utf-8") as text,
            (path / f"{split}.ids").open(encoding="utf-8") as ids,
        ):
            for i, (line, name) in enumerate(zip(text, ids, strict=True)):
                doc = name.strip()
                if doc not in docs:
                    docs[doc] = Book(f"brown-{split}", doc, doc, [])
                book = docs[doc]
                words = line.casefold().split()
                if i in blanks:
                    prefix = " ".join(words[: blanks[i]])
                    book.blanks.append(len(book.words) + len(WORD.findall(prefix)))
                book.words.extend(WORD.findall(line.casefold()))
        yield from docs.values()


class Index:
    """Index every held-out start. Keep all collisions and verify the actual words."""

    def __init__(self, books: list[Book]) -> None:
        """Pack each position and book number into one integer to limit memory."""
        self.books = books
        self.first: dict[int, int] = {}
        self.extra: dict[int, list[int]] = {}
        for k, book in enumerate(books):
            for i in range(len(book.words) - WIDTH + 1):
                key = hash(tuple(book.words[i : i + WIDTH]))
                location = i * len(books) + k
                if key in self.first:
                    self.extra.setdefault(key, []).append(location)
                else:
                    self.first[key] = location

    def find(self, train: list[str]) -> dict[int, list[Span]]:
        """Extend all aligned training blocks, skipping runs already extended."""
        found: dict[int, list[Span]] = defaultdict(list)
        ends: dict[tuple[int, int], int] = {}
        for j in range(0, len(train) - WIDTH + 1, WIDTH):
            block = train[j : j + WIDTH]
            key = hash(tuple(block))
            first = self.first.get(key)
            if first is None:
                continue
            for location in (first, *self.extra.get(key, [])):
                i, k = divmod(location, len(self.books))
                diagonal = k, i - j
                if j < ends.get(diagonal, 0):
                    continue
                held = self.books[k].words
                if held[i : i + WIDTH] != block:
                    continue
                left = 0
                while left < min(i, j) and held[i - left - 1] == train[j - left - 1]:
                    left += 1
                right = WIDTH
                limit = min(len(held) - i, len(train) - j)
                while right < limit and held[i + right] == train[j + right]:
                    right += 1
                ends[diagonal] = j + right
                found[k].append((i - left, j - left, left + right))
        return found


def coverage(spans: list[Span], side: int) -> int:
    """Count distinct covered word positions, even across multiple matches."""
    total = end = 0
    for start, length in sorted((s[side], s[2]) for s in spans):
        total += max(0, start + length - max(start, end))
        end = max(end, start + length)
    return total


def holdouts() -> list[Book]:
    """Load the two Gutenberg collections and, optionally, prepared Brown."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--brown",
        action="store_true",
        help="Also check prepared Brown dev and test documents and blank positions.",
    )
    args = parser.parse_args()
    books = [*pg19("validation"), *pg19("test"), *nltk()]
    if args.brown:
        books.extend(brown())
    return books


def main() -> None:
    """Print each matching pair and each book's union over all training books."""
    books = holdouts()
    index = Index(books)
    combined: dict[int, list[Span]] = defaultdict(list)
    seen = {b.doc for b in books}
    output = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    output.writerow(
        [
            "split",
            "held",
            "train",
            "held_words",
            "covered",
            "longest",
            "held_start",
            "train_start",
            "train_words",
            "train_covered",
            "held_title",
            "train_title",
            "covered31",
            "blanks",
            "matched_blanks",
        ]
    )
    count = total = 0
    for train in pg19("train"):
        if train.doc in seen:
            raise ValueError(f"Repeated book ID {train.doc}")
        seen.add(train.doc)
        count += 1
        total += len(train.words)
        for k, spans in sorted(index.find(train.words).items()):
            held = books[k]
            combined[k].extend(spans)
            i, j, length = max(spans, key=operator.itemgetter(2))
            output.writerow(
                (
                    held.split,
                    held.doc,
                    train.doc,
                    len(held.words),
                    coverage(spans, 0),
                    length,
                    i,
                    j,
                    len(train.words),
                    coverage(spans, 1),
                    held.title,
                    train.title,
                    "",
                    "",
                    "",
                )
            )
    print("Training books and words", count, total, file=sys.stderr)
    for k, held in enumerate(books):
        spans = combined[k]
        longest = max((s[2] for s in spans), default=0)
        guaranteed = [s for s in spans if s[2] >= 2 * WIDTH - 1]
        matched = sum(
            any(start <= i < start + n for start, _, n in spans) for i in held.blanks
        )
        output.writerow(
            (
                held.split,
                held.doc,
                "ALL",
                len(held.words),
                coverage(spans, 0),
                longest,
                "",
                "",
                "",
                "",
                held.title,
                "",
                coverage(guaranteed, 0),
                len(held.blanks),
                matched,
            )
        )


if __name__ == "__main__":
    main()
