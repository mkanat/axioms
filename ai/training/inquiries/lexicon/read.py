"""Look up the training election for a spelling, including reversed direction."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import ROOT, fold

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from pathlib import Path

    from ai.training.inquiries.data import Prompt

FOLDER = ROOT / "lexicon"
STOCK = FOLDER / "stock"
TURNS = ("first", "second", "third")
type Link = tuple[int, int]
type Inventory = dict[str, frozenset[str]]


class Support(NamedTuple):
    """Elected question → passage companions, with their training counts."""

    x: str
    y: str
    n: int
    a: int
    b: int


def table(name: str, folder: Path = STOCK) -> list[Support]:
    """Read a stored election, verifying both one-to-one constraints."""
    out = []
    with (folder / (name + ".tsv")).open(encoding="utf-8") as f:
        rows = csv.reader(f, delimiter="\t")
        if next(rows) != ["question", "passage", "N", "A", "B"]:
            raise ValueError(name)
        for x, y, n, a, b in rows:
            entry = Support(x, y, int(n), int(a), int(b))
            if x == y or entry.n < 1 or entry.n > min(entry.a, entry.b):
                raise ValueError(entry)
            out.append(entry)
    if len({r.x for r in out}) != len(out) or len({r.y for r in out}) != len(out):
        raise ValueError("One partner elected twice")
    return out


def lookup(rows: Iterable[Support], *, reverse: bool = False) -> Inventory:
    """Use only the one elected partner. Preserve an empty lookup for unknowns."""
    if reverse:
        return {r.y: frozenset((r.x,)) for r in rows}
    return {r.x: frozenset((r.y,)) for r in rows}


def links(turn: int = 2, *, reverse: bool = False, folder: Path = STOCK) -> Inventory:
    """Get question → passage or reversed links for a specified election."""
    if not 1 <= turn <= len(TURNS):
        raise ValueError("Choose turn 1, 2 or 3")
    return lookup(table(TURNS[turn - 1], folder), reverse=reverse)


def match(prompt: Prompt, rules: Mapping[str, frozenset[str]]) -> tuple[Link, ...]:
    """Return all aligned 0-based (question, passage) locations in the supplied text."""
    p, q = fold(prompt.passage), fold(prompt.question)
    return tuple(
        (i, j)
        for i, x in enumerate(q)
        if x in rules and x not in p
        for j, y in enumerate(p)
        if y in rules[x] and y not in q
    )
