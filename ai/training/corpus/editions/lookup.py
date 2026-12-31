"""Read parallel English verses, preserving the original book and chapter keys."""

from __future__ import annotations

from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

DEST = ROOT / "editions"
SOURCES = {
    "asv": "eng-asv",
    "bbe": "engBBE",
    "bsb": "engbsb",
    "dby": "engDBY",
    "web": "engwebp",
    "ylt": "engylt",
}
EDITIONS = tuple(SOURCES)
# fmt: off
BOOKS = (
    "GEN", "EXO", "LEV", "NUM", "DEU", "JOS", "JDG", "RUT", "1SA", "2SA", "1KI",
    "2KI", "1CH", "2CH", "EZR", "NEH", "EST", "JOB", "PSA", "PRO", "ECC", "SNG",
    "ISA", "JER", "LAM", "EZK", "DAN", "HOS", "JOL", "AMO", "OBA", "JON", "MIC",
    "NAM", "HAB", "ZEP", "HAG", "ZEC", "MAL", "MAT", "MRK", "LUK", "JHN", "ACT",
    "ROM", "1CO", "2CO", "GAL", "EPH", "PHP", "COL", "1TH", "2TH", "1TI", "2TI",
    "TIT", "PHM", "HEB", "JAS", "1PE", "2PE", "1JN", "2JN", "3JN", "JUD", "REV",
)
DEV = frozenset({
    "EZR", "NEH", "EST", "PRO", "JOL", "MIC", "NAM", "HAB", "ROM", "GAL", "HEB",
    "REV",
})
TEST = frozenset({
    "JOS", "JDG", "RUT", "JOB", "HOS", "AMO", "JON", "ZEC", "JHN", "PHP", "COL",
    "JAS", "1PE", "2PE", "1JN", "2JN", "3JN",
})
# fmt: on
SPLITS = ("train", "dev", "test")


def partition(book: str) -> str:
    """Keep the same book in the same split across all editions."""
    if book not in BOOKS:
        raise ValueError(f"Unknown book {book}")
    if book in DEV:
        return "dev"
    return "test" if book in TEST else "train"


class Ref(NamedTuple):
    """A USFM address with one-based chapter and verse."""

    book: str
    chapter: int
    verse: int

    def key(self) -> tuple[int, int, int]:
        """Restore the order of books in the source files."""
        return BOOKS.index(self.book), self.chapter, self.verse

    def follows(self, previous: Ref) -> bool:
        """Check for exact adjacency within a chapter, guarding against omitted verses."""
        return self[:2] == previous[:2] and self.verse == previous.verse + 1


class Row(NamedTuple):
    """One complete address shared across the requested texts."""

    row: int
    ref: Ref
    text: dict[str, tuple[str, ...]]


def rows(
    split: str, editions: Sequence[str] = EDITIONS, root: Path = DEST
) -> Iterator[Row]:
    """Read only the requested editions and reject truncated or unordered inputs."""
    if split not in SPLITS or not editions or len(set(editions)) != len(editions):
        raise ValueError("Expected one split and distinct editions")
    if any(e not in EDITIONS for e in editions):
        raise ValueError("Unknown edition")
    previous = (-1, 0, 0)
    with ExitStack() as files:
        ids = files.enter_context((root / f"{split}.ids").open(encoding="utf-8"))
        sources = [
            files.enter_context((root / f"{split}.{e}.txt").open(encoding="utf-8"))
            for e in editions
        ]
        for i, (key, *lines) in enumerate(zip(ids, *sources, strict=True)):
            book, chapter, verse = key.split()
            ref = Ref(book, int(chapter), int(verse))
            if (
                partition(book) != split
                or ref.chapter < 1
                or ref.verse < 1
                or ref.key() <= previous
            ):
                raise ValueError(f"Invalid or unordered address {ref}")
            previous = ref.key()
            text = {
                e: tuple(line.split()) for e, line in zip(editions, lines, strict=True)
            }
            if not all(text.values()):
                raise ValueError(f"Empty text at {ref}")
            yield Row(i, ref, text)
