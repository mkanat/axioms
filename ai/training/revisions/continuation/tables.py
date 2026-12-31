"""Decode the independent integer replies and the provenance of each observation."""

from __future__ import annotations

from array import array
from bisect import bisect_right
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

MISSING = 2**32 - 1
ANSWER = Struct("<6I")
RECEIPT = Struct("<39I45B3x")
PROPOSAL = Struct("<90I")
type Words = tuple[int, ...]


def numbers(path: Path) -> memoryview[int]:
    """Map a file of little-endian IDs."""
    return memoryview(mapped(path)).cast("I")


class Text:
    """Open paragraphs with zero-based offsets and End excluded."""

    def __init__(self, path: Path) -> None:
        """Check the terminal boundary."""
        self.starts = numbers(path / "starts")
        self.text = numbers(path / "text")
        if len(self.text) != self.starts[-1] or self.starts[0] != 2:
            raise ValueError("Bad text length")

    def row(self, i: int) -> Words:
        """Read the i-th paragraph as an ordinary tuple."""
        return tuple(self.text[self.starts[i] : self.starts[i + 1] - 1])


class Record(NamedTuple):
    """Only evidence known before writing and training site IDs."""

    state: int
    matched: int
    neighbors: int
    anchor: int
    width: int
    gap: int
    old_width: int
    nearest: int
    w: int
    current: int
    current_col: int
    n: int
    l1: int
    r1: int
    n1: int
    p1: int
    l3: int
    r3: int
    n3: int
    p3: int
    site: int
    column: int
    support: int
    votes: int
    before: int
    resume: int
    flags: int
    i: int
    j: int
    x: int
    y: int
    at: int
    flanks: int
    copies: int
    shifted: int
    slots: int
    joined: int
    raw_site: int


class Receipt(NamedTuple):
    """Repeated answers within one question share the same word list."""

    data: Record
    responses: dict[str, Words]


def pad(words: Sequence[int]) -> Words:
    """Keep up to six words with any earlier End padded to six."""
    reply = tuple(words[:6])
    return reply + (0,) * (6 - len(reply))


class Written:
    """Read issued proposals without dependence on the forecasting code."""

    def __init__(self, folder: Path) -> None:
        """Load only numeric records by default."""
        self.current = Text(folder / "current")
        self.old = Text(folder / "old")
        self.offsets = array(
            "I", (p - i - 2 for i, p in enumerate(self.current.starts))
        )
        out = folder / "written"
        self.labels = (out / "methods").read_text(encoding="ascii").splitlines()
        self.claims = mapped(out / "receipts")
        self.words = mapped(out / "words.bin")
        if (
            len(self.labels) != 44
            or len(self.claims) != RECEIPT.size * self.offsets[-1]
        ):
            raise ValueError("Unexpected reply file")

    def locate(self, i: int) -> tuple[int, int]:
        """Return zero-based row and count through this cut."""
        row = bisect_right(self.offsets, i) - 1
        return row, i - self.offsets[row] + 1

    def record(self, i: int) -> Record:
        """Recover the visible positions only."""
        return Record(*RECEIPT.unpack_from(self.claims, i * RECEIPT.size)[:38])

    def answer(self, i: int, method: str) -> Words:
        """Read one six-position reply."""
        row = RECEIPT.unpack_from(self.claims, i * RECEIPT.size)
        return ANSWER.unpack_from(
            self.words, (row[38] + row[39 + self.labels.index(method)]) * ANSWER.size
        )

    def full(self, i: int) -> Receipt:
        """Reconstruct every stored reply at one cut."""
        row = RECEIPT.unpack_from(self.claims, i * RECEIPT.size)
        pos = row[38] * ANSWER.size
        choices: list[Words] = list(
            ANSWER.iter_unpack(self.words[pos : pos + row[-1] * ANSWER.size])
        )
        responses: dict[str, Words] = {
            name: choices[j] for name, j in zip(self.labels, row[39:-1], strict=True)
        }
        return Receipt(Record(*row[:38]), responses)


class Names:
    """Read spellings only for examples, current-only comparison and diagnostics."""

    def __init__(self, folder: Path) -> None:
        """Append the held-out spellings to the training inventory."""
        self.words = (
            (folder.parent / "train" / "words").read_text(encoding="utf-8").splitlines()
        )
        self.known = len(self.words)
        self.words.extend((folder / "words").read_text(encoding="utf-8").splitlines())

    def show(self, ids: Sequence[int]) -> str:
        """Render only the actual tokens."""
        return " ".join(self.words[i] for i in ids if i and i != MISSING)
