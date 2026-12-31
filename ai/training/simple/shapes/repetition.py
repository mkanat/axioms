"""Check exact occurrences across all complete training units, after writing."""

from __future__ import annotations

import hashlib
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import SIMPLE, WORK, bodies, pairs

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.shapes.rows import Words


def digest(text: Words) -> bytes:
    """Represent a whole case-folded rendering by its SHA-256 digest."""
    return hashlib.sha256(" ".join(text).encode()).digest()


def record(folder: Path, work: Path, end: str) -> None:
    """Count repeated complete units and pairs, including material ineligible by length."""
    counts = [0, 0]
    with (work / "used").open("wb") as out:
        for _, en, simple in pairs(folder, "train"):
            for intro in (en, simple):
                rows = bodies(intro, end)
                for row in rows:
                    out.write(digest(row))
                    counts[0] += 1
                for a, b in pairwise(rows):
                    out.write(digest((*a, end, *b)))
                    counts[1] += 1
    print("complete training units", counts[0], "unit pairs", counts[1])


def known(work: Path) -> set[bytes]:
    """Read the digests without any positional training tables."""
    words: set[bytes] = set()
    with (work / "used").open("rb") as table:
        while text := table.read(32):
            if len(text) != 32:
                raise ValueError("Incomplete digest")
            words.add(text)
    return words


if __name__ == "__main__":
    record(SIMPLE, WORK, load().end)
