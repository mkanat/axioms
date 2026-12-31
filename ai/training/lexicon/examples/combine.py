"""Union and intersection of the exact signed observations in disjoint book sets."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.lexicon.examples.draw import OUT

if TYPE_CHECKING:
    from pathlib import Path


def combine(work: Path) -> tuple[int, int, int, int]:
    """Return the number of supported cells in each set, their union and intersection."""
    a = b = u = c = 0
    with (
        (work / "early.bin").open("rb") as early,
        (work / "late.bin").open("rb") as late,
        (work / "matrix.bin").open("wb") as union,
        (work / "shared.bin").open("wb") as shared,
    ):
        while block := early.read(1 << 20):
            n = len(block)
            other = late.read(n)
            if len(other) != n:
                raise ValueError("Truncated second table")
            left, right = (
                int.from_bytes(block, "little"),
                int.from_bytes(other, "little"),
            )
            union.write((left | right).to_bytes(n, "little"))
            shared.write((left & right).to_bytes(n, "little"))
            a += left.bit_count()
            b += right.bit_count()
            u += (left | right).bit_count()
            c += (left & right).bit_count()
        if late.read(1) or min(a, b) == 0 or a + b != u + c:
            raise ValueError("Inconsistent observations")
    return a, b, u, c


if __name__ == "__main__":
    print("early late union both", *combine(OUT))
