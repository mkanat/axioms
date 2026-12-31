"""Read individual paragraphs and their provenance without loading any labels."""

from __future__ import annotations

import mmap
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.corpus.links.fetch import DEST
from ai.training.corpus.links.merge import OFFSET, ROW

if TYPE_CHECKING:
    from pathlib import Path
    from types import TracebackType


class Page(NamedTuple):
    """The source revision contains the half-open interval [first, stop)."""

    page: int
    revision: int
    shard: int
    source_row: int
    first: int
    stop: int
    title: str
    url: str

    @property
    def revision_url(self) -> str:
        """Link directly to the revision supplying the displayed text."""
        return f"https://en.wikipedia.org/w/index.php?oldid={self.revision}"


class Link(NamedTuple):
    """One unambiguous literal display, for selecting or scoring probes only."""

    row: int
    start: int
    stop: int
    target: int
    char_start: int
    char_stop: int
    link_ordinal: int


class Target(NamedTuple):
    """A title can name one current page, none, or several."""

    key: int
    page: int | None
    status: str
    title: str


class _Files:
    def __init__(self, split: str, directory: Path) -> None:
        self.split = split
        self.directory = directory
        self._stack = ExitStack()

    def _map(self, name: str) -> mmap.mmap:
        with (self.directory / name).open("rb") as file:
            return self._stack.enter_context(
                mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
            )

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._stack.close()


def _interval(data: mmap.mmap, n: int) -> tuple[int, int]:
    if n < 0 or (n + 2) * OFFSET.size > len(data):
        raise IndexError(n)
    return OFFSET.unpack_from(data, n * OFFSET.size)[0], OFFSET.unpack_from(
        data, (n + 1) * OFFSET.size
    )[0]


def _count(index: mmap.mmap, data: mmap.mmap) -> int:
    """Reject stale or partial offset tables before reading any records."""
    if len(index) % OFFSET.size or OFFSET.unpack_from(index, -OFFSET.size)[0] != len(
        data
    ):
        raise ValueError("Incomplete byte offset table")
    return len(index) // OFFSET.size - 1


class Paragraphs(_Files):
    """Read plain text and audit information. No link file is opened."""

    def __init__(self, split: str, directory: Path = DEST) -> None:
        """Open the local row and page tables."""
        super().__init__(split, directory)
        self._rows = self._map(f"{split}.rows")
        self._text = self._map(f"{split}.txt")
        self._paths = self._map(f"{split}.paths")
        self._pages = self._map(f"{split}.pages")
        self._positions = self._map(f"{split}.pages.idx")
        self.page_count = _count(self._positions, self._pages)
        if len(self._rows) % ROW.size or self._location(len(self)) != (
            len(self._text),
            len(self._paths),
            self.page_count,
        ):
            raise ValueError(f"Incomplete paragraph table for {split}")

    def __len__(self) -> int:
        """Count paragraph rows."""
        return len(self._rows) // ROW.size - 1

    def _location(self, row: int) -> tuple[int, int, int]:
        if not 0 <= row <= len(self):
            raise IndexError(row)
        a, b, c = ROW.unpack_from(self._rows, row * ROW.size)
        return a, b, c

    def text(self, row: int) -> str:
        """Get the tokenized paragraph with original case and no line break."""
        start = self._location(row)[0]
        end = self._location(row + 1)[0]
        return self._text[start : end - 1].decode()

    def path(self, row: int) -> tuple[int, ...]:
        """Get zero-based indices through sections and their has_parts arrays."""
        start = self._location(row)[1]
        end = self._location(row + 1)[1]
        return tuple(map(int, self._paths[start : end - 1].split(b".")))

    def page(self, number: int) -> Page:
        """Read a page by zero-based ordinal in the structured split."""
        start, end = _interval(self._positions, number)
        fields = self._pages[start : end - 1].decode().split("\t")
        page, rev, shard, n, first, stop = map(int, fields[:6])
        return Page(page, rev, shard, n, first, stop, fields[6], fields[7])

    def by_row(self, row: int) -> Page:
        """Find the page containing one paragraph."""
        return self.page(self._location(row)[2])


class References(_Files):
    """Open evaluation evidence separately from all plain-text lookups."""

    def __init__(self, split: str, directory: Path = DEST) -> None:
        """Open only the sparse annotations and title directory."""
        super().__init__(split, directory)
        self._links = self._map(f"{split}.links.tsv")
        self._positions = self._map(f"{split}.links.idx")
        directory_name = "dev.targets" if split == "dev" else "targets"
        self._targets = self._map(f"{directory_name}.tsv")
        self._index = self._map(f"{directory_name}.idx")
        self.rows = _count(self._positions, self._links)
        self.targets = _count(self._index, self._targets)

    def links(self, row: int) -> list[Link]:
        """Return zero or more spans in left-to-right order."""
        start, end = _interval(self._positions, row)
        return [
            Link(*map(int, line.split(b"\t")))
            for line in self._links[start:end].splitlines()
        ]

    def target(self, key: int) -> Target:
        """Recover an opaque ID's destination, without guessing at redirects."""
        start, end = _interval(self._index, key - 1)
        raw, page, status, title = self._targets[start : end - 1].decode().split("\t")
        return Target(int(raw), None if page == "-" else int(page), status, title)
