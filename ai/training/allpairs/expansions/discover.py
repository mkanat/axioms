"""Align every eligible frame, keeping the line numbers witnessing an exchange."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator

type Words = tuple[str, ...]
DATA = ROOT / "tatoeba"
OUT = ROOT / "allpairs" / "expansions"


def rows() -> Iterator[Words]:
    """Use only raw prepared English rows."""
    with (DATA / "train.txt").open(encoding="utf-8") as stream:
        for line in stream:
            yield tuple(map(sys.intern, line.casefold().split()))


def witnesses(
    items: list[tuple[int, Words, int]], i: int
) -> Iterator[tuple[Words, str, int, int]]:
    """Constrain both exterior sequences and allow one to three inside words."""
    seen: dict[Words, tuple[Words, int] | dict[Words, int]] = {}
    for line, row, count in items:
        for size in range(1, min(3, len(row) - i, count - 3) + 1):
            if not row[i + size - 1][0].isalpha():
                break
            key = row[:i] + row[i + size :]
            part = row[i : i + size]
            old = seen.get(key)
            if old is None:
                seen[key] = (part, line)
            elif isinstance(old, tuple):
                if part != old[0]:
                    seen[key] = {old[0]: old[1], part: line}
            elif len(old) <= 4:
                old.setdefault(part, line)
    for group in seen.values():
        if isinstance(group, dict) and len(group) <= 4:
            yield from exchanges(group)


def exchanges(group: dict[Words, int]) -> Iterator[tuple[Words, str, int, int]]:
    """Compare disjoint occupants of differing width."""
    for phrase, a in group.items():
        if len(phrase) > 1:
            for other, b in group.items():
                if len(other) == 1 and other[0] not in phrase:
                    yield phrase, other[0], a, b


def main() -> None:
    """Write each shared exterior once per distinct ordered exchange."""
    OUT.mkdir(parents=True, exist_ok=True)
    items = [
        (line, row, sum(w[0].isalpha() for w in row))
        for line, row in enumerate(rows(), 1)
    ]
    i = 0
    with (OUT / "frames.tsv").open("w", encoding="utf-8") as stream:
        while items:
            for phrase, unit, a, b in witnesses(items, i):
                print(" ".join(phrase), unit, a, b, i, file=stream, sep="\t")
            i += 1
            items = [item for item in items if len(item[1]) > i and item[2] >= 4]


if __name__ == "__main__":
    main()
