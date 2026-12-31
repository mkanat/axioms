"""Replay question masking and a sample of signed positions via separate book postings."""

from __future__ import annotations

import hashlib
import os
from array import array
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.lexicon.examples.assess import keys
from ai.training.lexicon.examples.draw import OUT
from ai.training.lexicon.examples.panels import FULL, LEFT
from ai.training.lexicon.examples.positions import cases, codes, table
from ai.training.lexicon.observations.senses.screen import INDEX

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import BinaryIO


def read(f: BinaryIO, start: int, length: int) -> array[int]:
    """Read a range of 32-bit book observations by absolute index."""
    return array("I", os.pread(f.fileno(), 4 * length, 4 * start))


def book_ranges() -> tuple[list[int], list[str]]:
    """Locate each book's first token by paragraph number. Keep rejected books marked."""
    starts: list[int] = []
    groups: list[str] = []
    row = seen = 0
    with (
        (OUT / "books.tsv").open(encoding="ascii") as f,
        (INDEX / "starts").open("rb") as index,
    ):
        for line in f:
            _, n, _, keep = line.split()
            starts.append(read(index, row, 1)[0])
            row += int(n)
            seen += int(keep)
            groups.append("" if keep == "0" else "early" if seen <= 12000 else "late")
        if (row + 1) * 4 != os.fstat(index.fileno()).st_size:
            raise ValueError("Incorrect number of PG paragraphs")
    return starts, groups


def neighbors(window: array[int], center: int) -> Iterator[tuple[int, int]]:
    """Stop looking in one direction at a paragraph boundary."""
    for delta in (1, -1):
        for k in range(1, 7):
            j = center + k * delta
            if not 0 <= j < len(window) or window[j] == 0:
                break
            yield -k * delta, window[j]


def replay() -> None:
    """Compare all offsets and origins for 96 cue words, using every posting."""
    starts, groups = book_ranges()
    observed = codes(OUT / "origins.tsv")
    counts: array[int] = array("I", (INDEX / "counts").read_bytes())
    cue = codes(OUT / "cues.tsv")
    sample = sorted(
        (u for u in cue if 0 < counts[u + 1] - counts[u] <= 300),
        key=lambda u: hashlib.sha256(str(u).encode("ascii")).digest(),
    )[:96]
    expected = {
        (part, u, d): 0 for part in ("early", "late") for u in sample for d in FULL
    }
    total = retained = 0
    with (
        (INDEX / "text").open("rb") as text,
        (INDEX / "positions").open("rb") as posted,
    ):
        for u in sample:
            addresses = read(posted, counts[u], counts[u + 1] - counts[u])
            for p in addresses:
                total += 1
                group = groups[bisect_right(starts, p) - 1]
                begin = max(0, p - 6)
                window = read(text, begin, p + 7 - begin)
                if window[p - begin] != u:
                    raise ValueError("Posting disagrees with book stream")
                if not group:
                    continue
                retained += 1
                for d, r in neighbors(window, p - begin):
                    if r in observed:
                        expected[(group, u, d)] |= 1 << observed[r]
    if len(sample) != 96 or not retained:
        raise ValueError("Too few audit cues")
    for part in ("early", "late"):
        with table(OUT, part) as matrix:
            for u in sample:
                for d in FULL:
                    if matrix.at(u, d) != expected[(part, u, d)]:
                        raise ValueError(
                            f"Signed offset mismatch for {u} in {part} at {d}"
                        )
    print(
        "cue words",
        len(sample),
        "postings",
        total,
        "retained",
        retained,
        "signed origin sets",
        len(expected),
    )


def masked() -> None:
    """Check the prefix view against the full view and verify the held continuations."""
    offered = {c.n: c for c in cases(OUT, prefix=True)}
    alpha = codes(OUT / "alphabetic.tsv")
    seen: set[int] = set()
    n = 0
    for case, key in zip(cases(OUT, prefix=False), keys(), strict=True):
        if key.n != case.n or case.x in seen:
            raise ValueError("Repeated or misnumbered head")
        seen.add(case.x)
        a, b = (dict(r)[1] for r in case.uses[2:])
        required = a != b and a in alpha and b in alpha
        if required != bool(key.offer):
            raise ValueError("Missing or unsuitable offer")
        if not required:
            continue
        partial = offered.pop(case.n)
        if partial.offers != ((a, b) if key.offer == 1 else (b, a)):
            raise ValueError("Offer order disagrees with the two source continuations")
        original = tuple(tuple((i, u) for i, u in r if i in LEFT) for r in case.uses)
        if partial.x != case.x or partial.uses != original:
            raise ValueError("Prefix positions changed or include hidden material")
        n += 1
    if offered:
        raise ValueError("Additional questions not in source")
    print("different central spellings", len(seen), "continuations checked", n)


if __name__ == "__main__":
    replay()
    masked()
