"""Stream independent whole-book panels for the PG-19 follow-up."""

from __future__ import annotations

from csv import DictReader
from hashlib import sha256
from pathlib import Path
from sys import intern
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.voynich.construct.data import Rows
    from ai.training.voynich.construct.score import Values

BOOKS = Path("tmp/symbols/pg19")
PARTS = ("A1", "A2", "B1", "B2", "C", "H")


def batches(
    folder: Path = BOOKS, limit: int = 1_000_000
) -> Iterator[tuple[Rows, Values]]:
    """Check prepared text against the book manifest before closing each batch."""
    rows: Rows = []
    names: list[str] = []
    tokens = 0
    with (
        (folder / "books.tsv").open(encoding="utf8") as ledger,
        (folder / "train.txt").open("rb") as text,
        (folder / "train.ids").open("rb") as ids,
    ):
        for book in DictReader(ledger, delimiter="\t"):
            if book["split"] != "train":
                continue
            doc = book["id"]
            names.append(doc)
            digest = sha256()
            for _ in range(int(book["rows"])):
                line = text.readline()
                digest.update(line)
                if ids.readline().strip().decode() != doc:
                    raise ValueError(f"Book ID mismatch for {doc}")
                row = tuple(
                    intern(w.casefold()) for w in line.decode().split() if w.isalpha()
                )
                if row:
                    rows.append(row)
                    tokens += len(row)
            if digest.hexdigest() != book["sha256"]:
                raise ValueError(f"Unexpected text in {doc}")
            if tokens >= limit:
                yield rows, (names[0], names[-1], len(names), len(rows), tokens)
                rows = []
                names = []
                tokens = 0
