"""Stop a book immediately after an opening quote in a possible correction."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import MARKS, OUT, records

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.parallel.align import Row

WORK = OUT / "open"


class Cut(NamedTuple):
    """Coordinates and visible Masses at a cut. The endpoint is exclusive."""

    row: int
    stop: int
    word: str
    bridge: Row
    quote: str
    close: str


def ids(split: str) -> list[str]:
    """Keep the same 14,300 books for learning as the supplied-choices task."""
    if split in {"learn", "check"}:
        return records(learning=split == "learn")
    if split not in {"dev", "test"}:
        raise ValueError(f"Unknown split {split}")
    with (DEST / "books.tsv").open(encoding="utf-8") as f:
        return [line.split()[1] for line in f if line.startswith(split + "\t")]


def trigger(line: bytes) -> bool:
    """Locate possible notes without testing where the book ends."""
    low = line.lower()
    return b"transcrib" in low or b"errata" in low


def cuts(lines: Iterable[bytes]) -> Iterator[Cut]:
    """Expose only the words up to the new quoted position."""
    last = -1
    for i, line in enumerate(lines):
        if i > last and not trigger(line):
            continue
        words = line.decode().split()
        start = 0 if i <= last else len(words)
        previous = -1
        for j, w in enumerate(words):
            if trigger(w.encode()):
                last = i + 74
                start = min(start, j + 1)
            if w not in MARKS:
                continue
            if (
                previous - 2 >= start
                and 2 <= j - previous <= 7
                and words[previous - 2] in MARKS
                and words[previous - 1].isalpha()
            ):
                yield Cut(
                    i,
                    j + 1,
                    words[previous - 1],
                    tuple(words[previous + 1 : j]),
                    w,
                    words[previous],
                )
            previous = j


class Document(NamedTuple):
    """All possible stops in the original book data, withheld from the writer."""

    name: str
    lines: list[bytes]
    events: list[Cut]


def documents(books: Iterable[str]) -> Iterator[Document]:
    """Yield only books in which a prefix is eligible."""
    for book in books:
        lines = (DEST / "parts" / book).read_bytes().splitlines()
        found = list(cuts(lines))
        if found:
            yield Document(book, lines, found)
