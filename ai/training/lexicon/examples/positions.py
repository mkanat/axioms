"""Read only the observations and one supplied question view at a time."""

from __future__ import annotations

import mmap
from array import array
from contextlib import contextmanager
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.examples.panels import FULL, LEFT

if TYPE_CHECKING:
    from collections.abc import Generator, Iterator
    from pathlib import Path

type Slots = tuple[tuple[int, int], ...]
type Four = tuple[Slots, ...]


class Case(NamedTuple):
    """A 2 by 2 question with either no offers or two alternative endings."""

    n: int
    x: int
    offers: tuple[int, ...]
    uses: Four


def cases(work: Path, *, prefix: bool) -> Iterator[Case]:
    """Do not consult full contexts in prefix mode."""
    offsets = LEFT if prefix else FULL
    with (work / ("prefix.tsv" if prefix else "full.tsv")).open(encoding="ascii") as f:
        for line in f:
            n, x, *fields = map(int, line.split())
            offers = tuple(fields[:2]) if prefix else ()
            parts = fields[len(offers) :]
            if len(parts) != 4 * len(offsets):
                raise ValueError("Broken window")
            yield Case(
                n,
                x,
                offers,
                tuple(
                    tuple(zip(offsets, row, strict=True))
                    for row in batched(parts, len(offsets))
                ),
            )


def codes(path: Path) -> dict[int, int]:
    """Preserve the observed order of ID rows or columns."""
    labels = list(map(int, path.read_text(encoding="ascii").splitlines()))
    if not labels or len(set(labels)) != len(labels) or min(labels) <= 0:
        raise ValueError("Bad book IDs")
    return {label: i for i, label in enumerate(labels)}


class Matrix:
    """Each bit means one R occurred with the given signed offset to U."""

    def __init__(self, work: Path, data: mmap.mmap):
        """Open the exact row and origin inventories for this table."""
        self.data = data
        self.row = codes(work / "rows.tsv")
        self.origin = codes(work / "origins.tsv")
        self.alphabetic = codes(work / "alphabetic.tsv")
        self.cues = codes(work / "cues.tsv")
        self.central = codes(work / "central.tsv")
        self.counts: array[int] = array("I", (work / "exposure.bin").read_bytes())
        self.width = 8 * ((len(self.origin) + 63) // 64)
        self.size = len(self.central)
        self.mask = (1 << self.size) - 1
        self.anywhere: dict[int, int] = {}
        if len(data) != self.width * len(self.row) * len(FULL):
            raise ValueError("Bad table length")
        if (
            self.central.items() - self.origin.items()
            or self.cues.keys() - self.row.keys()
        ):
            raise ValueError("Bad alternative or cue inventory")

    def count(self, u: int) -> int:
        """Return zero for words outside the training vocabulary."""
        return self.counts[u] if 0 <= u < len(self.counts) else 0

    def at(self, u: int, i: int) -> int:
        """Return the set of R for which i is in M(U,R)."""
        if u not in self.row:
            return 0
        a = self.width * (len(FULL) * self.row[u] + FULL.index(i))
        return int.from_bytes(self.data[a : a + self.width], "little")

    def near(self, u: int) -> int:
        """Discard both magnitude and direction within the six-step limit."""
        if u not in self.anywhere:
            mask = 0
            for d in FULL:
                mask |= self.at(u, d)
            self.anywhere[u] = mask
        return self.anywhere[u]

    def bit(self, r: int) -> int:
        """Return a bit even for an offer outside the central inventory."""
        return 1 << self.origin[r] if r in self.origin else 0

    def allowed(self, case: Case) -> int:
        """Exclude X and every supplied Mass in this view from the alternatives."""
        forbidden = {w for row in case.uses for _, w in row}
        forbidden.update((case.x, *case.offers))
        return self.mask & ~sum(self.bit(w) for w in forbidden)


@contextmanager
def table(work: Path, name: str) -> Generator[Matrix]:
    """Map a single occupancy table and release it before visiting another."""
    with (
        (work / (name + ".bin")).open("rb") as f,
        mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data,
    ):
        yield Matrix(work, data)
