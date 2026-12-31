"""Find lower-case intervals that recur between capitalized opening Masses."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.boundaries.run import Positions, sample
from ai.training.completion.index import Index
from ai.training.name_endings.forms import LOWER, OUT, SOURCE, UPPER, read

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

type Span = tuple[int, ...]


def gaps(index: Index, forms: Sequence[int], markers: set[int]) -> Counter[Span]:
    """Count closed intervals in an independent systematic sample of openings."""
    starts, text = index.starts, index.text
    observations: Counter[Span] = Counter()
    for row in range(8, len(starts) - 1, 16):
        start, stop = starts[row : row + 2]
        if forms[start] != UPPER:
            continue
        for end in range(start + 2, min(start + 6, stop - 2)):
            if forms[end] == LOWER:
                continue
            if (
                forms[end] == UPPER
                and text[end + 1] in markers
                and all(
                    forms[k] == LOWER and text[k] not in markers
                    for k in range(start + 1, end)
                )
            ):
                observations[tuple(text[start + 1 : end])] += 1
            break
    return observations


def train(index: Index, dest: Path) -> None:
    """Save frequent interior Collections using only training rows."""
    markers = Positions.observe(sample(index)).ranked(4)
    print("Right markers", markers)
    with read(dest / "forms") as forms:
        observed = gaps(index, memoryview(forms), set(index.encode(markers)))
    lines = [
        f"{n}\t{' '.join(index.words[w] for w in item)}\n"
        for item, n in observed.most_common()
    ]
    print("".join(lines[:20]))
    (dest / "gaps.tsv").write_text("".join(lines), encoding="utf-8")


def load(index: Index, dest: Path, n: int) -> frozenset[Span]:
    """Read the leading n intervals in observation order at a tie."""
    lines = (dest / "gaps.tsv").read_text(encoding="utf-8").splitlines()
    return frozenset(tuple(index.encode(x.split()[1:])) for x in lines[:n])


if __name__ == "__main__":
    train(Index(SOURCE / "index"), OUT)
