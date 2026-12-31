"""Read the training and decision tables independently of the writers."""

from __future__ import annotations

from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

CODE = Path(__file__).parent
DATA = ROOT / "prose" / "opening"
EARLIER = ROOT / "prose" / "literal" / "earlier"
PILOT = ROOT / "prose" / "pilot"
FRAME = Struct("<6I2Q")
SITE = Struct("<2I4B")
RECORD = Struct("<5I4B24I")
WRITTEN = Struct("<7I")
type Tokens = tuple[int, ...]


def mapped(path: Path) -> memoryview[int]:
    """Map a file of fixed-size records."""
    if not path.stat().st_size:
        return memoryview(b"")
    with path.open("rb") as f:
        return memoryview(mmap(f.fileno(), 0, access=ACCESS_READ))


def numbers(path: Path) -> memoryview[int]:
    """Read IDs on a little-endian machine."""
    return mapped(path).cast("I")


class Text:
    """Read one row or any prefix, always excluding the terminal zero."""

    def __init__(self, folder: Path) -> None:
        """Locate the positions and row boundaries."""
        self.starts = numbers(folder / "starts")
        self.text = numbers(folder / "text")

    def row(self, r: int, q: int | None = None) -> memoryview[int]:
        """Return all or the first q real positions."""
        start = self.starts[r]
        return self.text[start : self.starts[r + 1] - 1 if q is None else start + q]


class Site(NamedTuple):
    """One training position, including the first return offset."""

    row: int
    cut: int
    width: int
    step: int
    tier: int

    def answer(self, train: Text, visible: Sequence[int], width: int = 0) -> Tokens:
        """Splice the visible opening into the physical donor without markers."""
        row = train.row(self.row)
        words = (*row[self.cut : self.cut + 11], 0)
        if width and self.step < 6:
            words = (
                words[: self.step]
                + tuple(visible[:width])
                + words[self.step + self.width :]
            )
        return words[:6]


class Matrix:
    """Physical training witnesses in the independent order of each frame."""

    def __init__(self, folder: Path) -> None:
        """Read all frames, keeping individual sites on disk."""
        self.frames = mapped(folder / "frames")
        self.sites = mapped(folder / "sites")

    def site(self, index: int) -> Site:
        """Translate a recorded decision into a donor address."""
        return Site._make(SITE.unpack_from(self.sites, index * SITE.size)[:5])


class Vote(NamedTuple):
    """Number of exact supporters, tie flag and first supporting site."""

    votes: int
    tie: int
    index: int


class Stats(NamedTuple):
    """Number of sites, pages and observed returns."""

    sites: int
    pages: int
    returns: int


class Decision(NamedTuple):
    """A vote before and after holding the closest interior fixed."""

    number: int
    row: int
    cut: int
    frame: int
    repeats: int
    width: int
    left: int
    right: int
    original: Stats
    earlier: Vote
    exact: int
    length: int
    first: int
    retained: Stats
    literal: Vote
    column: Vote
    move: Vote
    step: Vote


def decisions(path: Path) -> Iterator[Decision]:
    """Parse a ledger sorted by request address."""
    for v in RECORD.iter_unpack(mapped(path)):
        yield Decision(
            v[0],
            v[1],
            v[2],
            v[3],
            v[4],
            v[5],
            v[6],
            v[7],
            Stats._make(v[9:12]),
            Vote._make(v[12:15]),
            v[15],
            v[16],
            v[17],
            Stats._make(v[18:21]),
            Vote._make(v[21:24]),
            Vote._make(v[24:27]),
            Vote._make(v[27:30]),
            Vote._make(v[30:33]),
        )
