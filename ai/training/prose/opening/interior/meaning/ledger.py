"""Read scored pairs, optionally including attached link labels."""

from __future__ import annotations

from itertools import starmap
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.ledger import mapped

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.ledger import Tokens

INTERVAL = Struct("<6I")
SLOT = Struct("<3I")
OFFER = Struct("<10I")
QUESTION = Struct("<9I")
REFERENCE = Struct("<15I")
EXACT, CLEAR, FIRST = 1, 2, 4


class Question(NamedTuple):
    """One alphabetic start of an author link, including cases with no donor."""

    number: int
    row: int
    position: int
    page: int
    word: int
    width: int
    key: int
    flags: int
    n: int


class Reference(NamedTuple):
    """All text-only evidence precedes row, page and label information."""

    site: int
    at: int
    flags: int
    mass: int
    aligned: int
    reverse: int
    near: int
    near_back: int
    best: int
    distance: int
    row: int
    page: int
    key: int
    width: int
    same: int

    def ranks(self) -> Tokens:
        """All choices use only the first ten fields of the record."""
        return (
            self.aligned,
            self.mass,
            self.reverse,
            0,
            self.near,
            self.near_back,
            self.aligned - self.near,
            self.reverse - self.near_back,
            self.best,
            -self.distance,
            self.mass << 32 | self.aligned,
            self.mass << 32 | self.reverse,
        )


RULES = (
    "aligned",
    "mass",
    "reverse",
    "earliest",
    "near",
    "near_back",
    "far",
    "far_back",
    "any",
    "length",
    "mass_aligned",
    "mass_reverse",
)


def winners(offers: list[Reference]) -> list[Reference]:
    """Select one physical occurrence per rule, retaining the earliest on ties."""
    if len(offers) <= 1:
        return offers * len(RULES)
    held = offers[:1] * len(RULES)
    lead = list(offers[0].ranks())
    for candidate in offers[1:]:
        for j, k in enumerate(candidate.ranks()):
            if k > lead[j]:
                lead[j] = k
                held[j] = candidate
    return held


def questions(path: Path) -> Iterator[tuple[Question, list[Reference]]]:
    """Yield all label opportunities in original cut and spelling order."""
    data = mapped(path)
    pos = 0
    previous = (-1, -1)
    while pos < len(data):
        x = Question(*QUESTION.unpack_from(data, pos))
        if (x.number, x.position) <= previous:
            raise ValueError("Broken request order")
        previous = x.number, x.position
        pos += QUESTION.size
        stop = pos + x.n * REFERENCE.size
        if stop > len(data):
            raise ValueError("Partial reference record")
        candidates = list(starmap(Reference, REFERENCE.iter_unpack(data[pos:stop])))
        yield x, candidates
        pos = stop
