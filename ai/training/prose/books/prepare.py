"""Use the existing PG-19 spelling index with one book ordinal per paragraph."""

from __future__ import annotations

import argparse
import csv
import hashlib
import struct
import sys
from array import array
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.overlap import excluded
from ai.training.corpus.pg19 import DEST
from ai.training.prose.prepare import Stats, encoded, letters, vocabulary

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

BASE = ROOT / "prose" / "books"
EXPECTED = {
    "train": Stats(28600, 37304246, 2379580332),
    "dev": Stats(32, 27742, 1711717),
    "test": Stats(59, 82955, 4330861),
}


class Book(NamedTuple):
    """The source digest covers the original prepared paragraphs."""

    name: str
    rows: int
    tokens: int
    digest: str


def inventory(source: Path, split: str, omit: set[str]) -> list[Book]:
    """Preserve the existing book order, checking disjointness before filtering."""
    names: set[str] = set()
    digests: set[str] = set()
    dropped: set[str] = set()
    kept: list[Book] = []
    with (source / "books.tsv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            book = Book(row["id"], int(row["rows"]), int(row["tokens"]), row["sha256"])
            if book.name in names or book.digest in digests:
                raise ValueError(f"Repeated book {book.name}")
            if not book.rows or book.tokens < book.rows:
                raise ValueError(f"Missing paragraphs in {book.name}")
            names.add(book.name)
            digests.add(book.digest)
            if row["split"] == split:
                if book.name in omit:
                    dropped.add(book.name)
                else:
                    kept.append(book)
    if not kept or dropped != omit or (split == "train" and dropped):
        raise ValueError("Inconsistent book selection")
    return kept


def link_index(source: Path, base: Path) -> Path:
    """Share only the immutable spelling and occurrence tables."""
    index = (source / "index").resolve(strict=True)
    local = base / "links" / "index"
    local.parent.mkdir(parents=True, exist_ok=True)
    if not local.is_symlink():
        local.symlink_to(index, target_is_directory=True)
    if local.resolve(strict=True) != index:
        raise ValueError("Index link points to a different training partition")
    return local


def paragraphs(source: Path, books: list[Book]) -> Iterator[str]:
    """Verify the retained prepared parts before encoding in their original order."""
    for book in books:
        content = (source / "parts" / book.name).read_bytes()
        if hashlib.sha256(content).hexdigest() != book.digest:
            raise ValueError(f"Wrong book revision for {book.name}")
        lines = content.decode().split("\n")
        if lines.pop() or len(lines) != book.rows:
            raise ValueError(f"Wrong rows in {book.name}")
        yield from lines


def boundaries(books: list[Book], path: Path) -> Stats:
    """Match every book boundary in the occurrence index to its stated token count."""
    rows, tokens = 0, 0
    with (path / "starts").open("rb") as positions:
        if positions.read(4) != struct.pack("<I", 2):
            raise ValueError("Invalid initial boundary")
        for book in books:
            rows += book.rows
            tokens += book.tokens
            positions.seek(4 * rows)
            if positions.read(4) != struct.pack("<I", tokens + rows + 2):
                raise ValueError(f"Unexpected boundary after {book.name}")
        if positions.read(1) or (path / "text").stat().st_size != 4 * (
            tokens + rows + 2
        ):
            raise ValueError("Inconsistent paragraph count or token count")
    return Stats(len(books), rows, tokens)


def build(source: Path, base: Path, split: str, omit: set[str]) -> Stats:
    """Write the shared prose files without duplicating the training positions."""
    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise ValueError("Requires four-byte little-endian integers")
    index = link_index(source, base)
    books = inventory(source, split, omit)
    dest = base / "prose" / split
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "pages").open("wb") as pages:
        for i, book in enumerate(books):
            (array("I", [i]) * book.rows).tofile(pages)
    if split == "train":
        stats = boundaries(books, index)
        with (source / "train.ids").open("rb") as stream:
            for book in books:
                expected = (book.name + "\n").encode() * book.rows
                if stream.read(len(expected)) != expected:
                    raise ValueError(f"Unexpected training book ID at {book.name}")
            if stream.read(1):
                raise ValueError("Unexpected training books")
        with (index / "words").open(encoding="utf-8") as words:
            letters((w.rstrip("\n") for w in words), dest / "letters")
        with (index / "counts").open("rb") as counts:
            counts.seek(-4, 2)
            if (
                counts.read() != struct.pack("<I", stats.tokens)
                or (index / "positions").stat().st_size != 4 * stats.tokens
            ):
                raise ValueError("Missing training observations")
        return stats
    ids = vocabulary(index)
    known = len(ids)
    size = encoded(paragraphs(source, books), ids, dest)
    stats = boundaries(books, dest)
    if size != stats.tokens:
        raise ValueError("Inconsistent number of openings")
    with (dest / "new").open("w", encoding="utf-8") as output:
        for word, number in ids.items():
            if number >= known:
                print(word, file=output)
    letters(ids, dest / "letters")
    return stats


def prepare(split: str) -> None:
    """Check the prepared inventory against the frozen holdout sizes."""
    omit = set() if split == "train" else excluded(split)
    if (DEST / "ready").read_bytes() != b"PG-19\n":
        raise ValueError("Prepare PG-19 first")
    stats = build(DEST, BASE, split, omit)
    if stats != EXPECTED[split]:
        raise ValueError(f"Unexpected {split} inventory {stats}")
    print(split, stats, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=list(EXPECTED))
    prepare(parser.parse_args().split)
