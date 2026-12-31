"""Reconstruct orders and ranks directly from a few small adjacent pair lists."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from itertools import batched, starmap
from os import POSIX_FADV_RANDOM, posix_fadvise, pread
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.joint.mobility.equal.report import SHAPES, Sites
from ai.training.prose.overlap.replies.joint.mobility.equal.run import RECORD, directory
from ai.training.prose.overlap.replies.joint.mobility.report import PAIRS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import BinaryIO

    from ai.training.prose.overlap.pairs.audit import Answer


WORD = Struct("<I")
BOUNDS = Struct("<2I")
LIMIT = 256
SAMPLE = 50
ADJACENT = tuple(i for i, s in enumerate(SHAPES) if s.fixed == 1)


def select(work: Path) -> Iterator[tuple[Answer, tuple[Sites, ...]]]:
    """Keep one proposal for each of the first fifty small nearest fixed pairs."""
    seen: set[tuple[int, int]] = set()
    rows = read(SIX, work / "words")
    records = batched(starmap(Sites, read(RECORD, work / "sites")), len(SHAPES))
    for row, block in zip(rows, records, strict=True):
        pair = row[4], row[5]
        count = block[ADJACENT[0]].n
        if pair not in seen and 1 <= count <= LIMIT:
            seen.add(pair)
            yield row, block
            if len(seen) == SAMPLE:
                break


class Index:
    """Read bounded pieces of the positional index without scanning the text."""

    def __init__(self, counts: BinaryIO, positions: BinaryIO, text: BinaryIO) -> None:
        """Use small reads for this sparse check."""
        self.counts = counts.fileno()
        self.positions = positions.fileno()
        self.text = text.fileno()
        self.visits = 0
        for fd in (self.counts, self.positions, self.text):
            posix_fadvise(fd, 0, 0, POSIX_FADV_RANDOM)

    def previous(self, index: int) -> int:
        """Read a preceding Mass for binary search within one final Mass."""
        self.visits += 1
        (end,) = WORD.unpack(pread(self.positions, WORD.size, index * WORD.size))
        return int(WORD.unpack(pread(self.text, WORD.size, (end - 1) * WORD.size))[0])

    def windows(self, y: int, c: int) -> list[tuple[int, Answer]] | None:
        """Sort the complete adjacent-pair posting list back into training order."""
        low, high = BOUNDS.unpack(pread(self.counts, BOUNDS.size, c * WORD.size))
        values = range(high)
        start = bisect_left(values, y, low, high, key=self.previous)
        stop = bisect_left(values, y + 1, start, high, key=self.previous)
        if stop - start > LIMIT:
            return None
        self.visits += stop - start
        raw = pread(self.positions, (stop - start) * WORD.size, start * WORD.size)
        rows = []
        for (end,) in WORD.iter_unpack(raw):
            origin = max(end - 5, 0)
            words = pread(self.text, (end - origin + 1) * WORD.size, origin * WORD.size)
            row = tuple(q[0] for q in WORD.iter_unpack(words))
            if row[-2:] != (y, c):
                raise ValueError("Incorrect posting")
            rows.append((end, row))
        return sorted(rows)


def recompute(windows: list[tuple[int, Answer]], x: int, distance: int) -> Sites:
    """Slice each ordered window, discarding positions that cross a boundary."""
    candidates = [
        (end - distance, row[-distance - 1])
        for end, row in windows
        if len(row) > distance and 0 not in row[-distance - 1 :]
    ]
    observed = [(i, p) for i, (p, mass) in enumerate(candidates, 1) if mass == x]
    if not observed:
        return Sites(len(candidates), 0, 0, 0, 0, 0)
    return Sites(
        len(candidates),
        len(observed),
        observed[0][0],
        observed[-1][0],
        observed[0][1],
        observed[-1][1],
    )


def verify(index: Path, work: Path) -> None:
    """Compare all sixteen X questions for each selected pair within the read budget."""
    tried = skipped = checked = positive = repeated = 0
    with (
        (index / "counts").open("rb") as counts,
        (index / "positions").open("rb") as positions,
        (index / "text").open("rb") as text,
    ):
        table = Index(counts, positions, text)
        for row, block in select(work):
            tried += 1
            windows = table.windows(row[4], row[5])
            if windows is None:
                skipped += 1
                continue
            for i in ADJACENT:
                s = SHAPES[i]
                x, _ = PAIRS[s.pair]
                sites = recompute(windows, row[x], s.new)
                if sites != block[i]:
                    raise ValueError("Ranks differ from independent posting order")
                checked += 1
                positive += sites.k > 0
                repeated += sites.k > 1
        if table.visits > SAMPLE * (LIMIT + 64):
            raise ValueError("Unexpected number of posting visits")
        print(
            "pairs selected",
            tried,
            "over limit",
            skipped,
            "posting reads",
            table.visits,
        )
    print("ranks checked", checked, "positive", positive, "repeated", repeated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    verify(ROOT / "links" / "index", directory(ROOT / "prose", args.split))
