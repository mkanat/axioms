"""Check One by finding every witness of the proposed longest suffix afresh."""

from __future__ import annotations

import argparse
import mmap
from array import array
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

ROOT = Path("tmp/symbols")
LEADS = ROOT / "encyclopedia"
INDEX = LEADS / "index"
STUDY = ROOT / "recurrence"
ORIGINAL = STUDY / "encyclopedia"
ONE = ROOT / "prose/literal/earlier/prose/literal"
WORK = STUDY / "single/checks"
type Words = tuple[int, ...]


def ints(path: Path) -> memoryview[int]:
    """Share the read-only position tables."""
    with path.open("rb") as f:
        return memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)).cast("I")


def reply(tokens: Sequence[int], start: int) -> Words:
    """Stop after six positions or include the first End."""
    piece = tuple(tokens[start : start + 6])
    return piece[: piece.index(0) + 1] if 0 in piece else piece


class Result(NamedTuple):
    """Preserve the two possible winning locations under opposite site order."""

    positions: int
    votes: int
    earliest: int
    latest: int
    tied: bool


def count(
    text: Sequence[int], positions: Iterator[int], width: int, previous: set[int]
) -> Result:
    """Count literal responses in simple textual order and exclude longer matches."""
    tally: dict[Words, list[int]] = {}
    n = 0
    last = 0
    for p in positions:
        if p <= last or text[p - width] in previous:
            raise ValueError("Duplicate, disordered or longer matching occurrence")
        last = p
        n += 1
        z = reply(text, p + 1)
        if z not in tally:
            tally[z] = [0, p, p]
        record = tally[z]
        record[0] += 1
        record[2] = p
    maximum = max(a[0] for a in tally.values())
    first = next(r[1] for r in tally.values() if r[0] == maximum)
    latest = max(r[2] for r in tally.values() if r[0] == maximum)
    return Result(
        n, maximum, first, latest, sum(r[0] == maximum for r in tally.values()) > 1
    )


class Search:
    """Use the rarest matching triple, wherever it occurs within the suffix."""

    def __init__(self, directory: Path = INDEX) -> None:
        """Use the index ordered by final ID and the two preceding IDs."""
        self.text = ints(directory / "text")
        self.positions = ints(directory / "positions")
        self.counts = ints(directory / "counts")

    def before(self, p: int) -> tuple[int, int]:
        """Use the true order of the two predecessors within a paragraph."""
        return self.text[p - 1], self.text[p - 2] if self.text[p - 1] else 0

    def band(self, s: Words, i: int) -> tuple[int, int, int]:
        """Locate all occurrences of the three successive positions ending at i."""
        w = s[i]
        left, right = self.counts[w : w + 2]
        a, b = s[i - 1], s[i - 2]
        lo = bisect_left(self.positions, (a, b), left, right, key=self.before)
        hi = bisect_left(self.positions, (a, b + 1), lo, right, key=self.before)
        return hi - lo, lo, i

    def occurrences(self, s: Words) -> Iterator[int]:
        """Check the full contiguous run before reporting its final positions."""
        n, lo, i = min(self.band(s, j) for j in range(2, len(s)))
        key = array("I", s)
        for p in self.positions[lo : lo + n]:
            start = p - i
            if start >= 2 and self.text[start : start + len(s)] == key:
                yield start + len(s) - 1


def offsets(split: str) -> list[int]:
    """Count the original words on all earlier pages."""
    starts = [0]
    with (LEADS / f"{split}.txt").open(encoding="utf-8") as f:
        for line in f:
            starts.append(starts[-1] + len(line.split()))
    return starts


def group(
    split: str, one: Sequence[int]
) -> tuple[dict[Words, set[int]], list[tuple[Words, int]]]:
    """Request each distinct suffix once, preserving all preceding words."""
    starts = offsets(split)
    if 8 * starts[-1] != len(one):
        raise ValueError("Unexpected number of requests")
    earlier: dict[Words, set[int]] = defaultdict(set)
    requests = []
    with (ORIGINAL / f"{split}.requests").open(encoding="ascii") as f:
        for record in f:
            r, q, *tokens = map(int, record.split())
            at = 8 * (starts[r] + q - 1)
            width = one[at]
            tokens = tokens[:q]
            if len(tokens) != q or not 3 <= width <= q:
                raise ValueError("Unexpected suffix length")
            key = tuple(tokens[-width:])
            previous = earlier[key]
            if q > width:
                previous.add(tokens[-width - 1])
            requests.append((key, at))
    return earlier, requests


def run(split: str) -> None:
    """Check every distinct suffix used at an eligible writing position."""
    one = ints(ONE / f"{split}.one")
    earlier, requests = group(split, one)
    search = Search()
    cache = {
        s: count(search.text, search.occurrences(s), len(s), values)
        for s, values in earlier.items()
    }
    tied = 0
    used = 0
    reverse: array[int] = array("I")
    for key, i in requests:
        v = cache[key]
        if (v.positions, v.earliest, v.votes, int(v.tied)) != (
            one[i + 1],
            one[i + 3],
            one[i + 4],
            one[i + 7] & 1,
        ):
            raise ValueError(("Incorrect winning vote", i // 8))
        used += v.positions
        tied += v.tied
        reverse.append(v.latest)
    WORK.mkdir(parents=True, exist_ok=True)
    with (WORK / f"{split}.reverse").open("wb") as f:
        reverse.tofile(f)
    print("split openings suffixes counted_positions ballot_positions tied")
    print(
        split,
        len(requests),
        len(cache),
        sum(x.positions for x in cache.values()),
        used,
        tied,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
