"""Read the already issued choices. Request numbers only locate the visible cut."""

from __future__ import annotations

from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.sample import Opening

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.live.names import Words


ISSUED = Struct("<112I")
RULES = (
    "copy",
    "seen",
    "any",
    "near",
    "halves",
    "visible",
    "exact",
    "intact",
    "varied",
    "elsewhere",
    "shift",
    "free",
    "first",
    "last",
    "majority",
)
BASES = ("combined", "history", "strong", "one")
OFFERS = 37
EXACT = OFFERS + RULES.index("exact") * 5


def entries(path: Path) -> Iterator[Words]:
    """Read the fixed-width little-endian rows of rules.hpp."""
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4096 * ISSUED.size), b""):
            yield from ISSUED.iter_unpack(block)


class Request(NamedTuple):
    """An original opening plus the two precommitted first offers."""

    q: Opening
    d: int
    base: Words
    changed: Words


def sample(source: Path, path: Path) -> Iterator[Request]:
    """Take the first actual disjoint h=3 exact change per article."""
    row = 0
    previous = -1
    with (
        mapped(source / "starts") as a,
        mapped(source / "pages") as b,
        memoryview(a).cast("I") as starts,
        memoryview(b).cast("I") as pages,
    ):
        for record in entries(path):
            n, h, overlap = record[:3]
            if h != 3 or overlap or not (record[EXACT + 4] & 1):
                continue
            base = record[13:16]
            changed = record[EXACT + 1 : EXACT + 4]
            if changed == base:
                continue
            while n + row + 3 >= starts[row + 1]:
                row += 1
            if pages[row] == previous:
                continue
            previous = pages[row]
            q = Opening(n, previous, row, n + row + 3 - starts[row])
            yield Request(q, record[EXACT], base, changed)
