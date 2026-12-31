"""Inspect the two sets of observed positions without reopening the hidden words."""

from __future__ import annotations

from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.mutual.run import OUT
from ai.training.prose.opening.interior.resolve.run import DEST, starts
from ai.training.prose.opening.ledger import mapped, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.interior.resolve.run import Start
    from ai.training.prose.opening.ledger import Tokens


NAMES = (
    "one",
    "edge",
    "tie",
    "outside",
    "common",
    "common_one",
    "open_common",
    "open_common_one",
    "common_edge",
    "prefix",
    "prefix_one",
    "prefix_edge",
    "mass",
    "mass_one",
    "mass_edge",
    "reverse",
    "reverse_one",
    "reverse_edge",
    "open_prefix",
    "open_prefix_one",
    "open_prefix_edge",
)
RECORD = Struct(f"<{12 + len(NAMES)}I")
MISSING = 2**32 - 1


class Header(NamedTuple):
    """Numbers of offers from A, G and D, followed by suffix evidence."""

    number: int
    row: int
    cut: int
    a: int
    g: int
    d: int
    width: int
    sites: int


class Literal(NamedTuple):
    """Earliest address and first contributor outside all alignment articles."""

    first: int
    outside: int
    words: Tokens


class Alignment(NamedTuple):
    """Tie order by score, number attaining it and earliest remaining address."""

    first: int
    score: Tokens
    best: int
    count: int
    words: Tokens


class Menu(NamedTuple):
    """Offers ordered by earliest site within each voting group."""

    h: Header
    a: memoryview[int]
    g: memoryview[int]

    def literal(self, i: int) -> Literal:
        """Read the training positions that determine ordinary and outside order."""
        p = 8 * i
        return Literal(self.a[p], self.a[p + 1], tuple(self.a[p + 2 : p + 8]))

    def alignment(self, j: int) -> Alignment:
        """Read the training evidence for a single symbolic proposal."""
        p = 12 * j
        return Alignment(
            self.g[p],
            tuple(self.g[p + 1 : p + 4]),
            self.g[p + 4],
            self.g[p + 5],
            tuple(self.g[p + 6 : p + 12]),
        )

    def words(self, index: int) -> Tokens:
        """Look up a local label, with all literal labels numbered first."""
        if not 0 <= index < self.h.a + self.h.g:
            raise IndexError(index)
        if index < self.h.a:
            i = 8 * index + 2
            return tuple(self.a[i : i + 6])
        j = 12 * (index - self.h.a) + 6
        return tuple(self.g[j : j + 6])


class Selection(NamedTuple):
    """The strongest four comparisons and the selected labels on both sides."""

    ordinary: int
    outside: int
    amount: int
    reversed: int
    labels: Tokens


def menus(path: Path) -> Iterator[Menu]:
    """Read variable-length records including all contributing leaders."""
    raw = numbers(path)
    pos = 0
    while pos < len(raw):
        h = Header._make(raw[pos : pos + 8])
        first = pos + 8
        middle = first + 8 * h.a
        pos = middle + 12 * h.g
        if h.a < 2 or h.g < 2 or h.d > h.a or pos > len(raw):
            raise ValueError("Incomplete proposal table")
        yield Menu(h, raw[first:middle], raw[middle:pos])


class Trial(NamedTuple):
    """One earlier pair of ties, with all offers and the new choices."""

    old: Start
    menu: Menu
    choices: Selection

    def spellings(self) -> dict[str, Tokens]:
        """Materialize all written replies. Check the three earlier decisions."""
        h = self.menu.h
        picks = self.choices.labels
        values = {i: self.menu.words(i) for i in set(picks)}
        out = {name: values[i] for name, i in zip(NAMES, picks, strict=True)}
        if (out["one"], out["edge"], out["tie"]) != (
            self.old.one,
            *self.old.entry.answers[:2],
        ):
            raise ValueError((h.number, "Different original reply"))
        return out


def trials(split: str) -> Iterator[Trial]:
    """Require literal and alignment choices at the same writing position."""
    offers = menus(OUT / f"{split}.offers")
    choices = RECORD.iter_unpack(mapped(OUT / f"{split}.choices"))
    original = (x for x in starts(DEST / f"{split}.table") if x.tied)
    for menu, z, x in zip(offers, choices, original, strict=True):
        if z[:8] != menu.h or z[:3] != x.entry[:3] or z[6:8] != (x.width, x.sites):
            raise ValueError("Inconsistent writing positions")
        yield Trial(x, menu, Selection(z[8], z[9], z[10], z[11], z[12:]))
