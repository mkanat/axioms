"""Find minimal exchanges that leave both ends of an English row unchanged."""

from __future__ import annotations

import os
import sys
from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

DATA = ROOT / "tatoeba"
BASE = ROOT / "rephrase"
PROFILE = os.environ.get("REPHRASE_TRAIN", "")
if PROFILE not in {"", "no_ck", "matched"}:
    raise ValueError("Unknown training split")
OUT = BASE / PROFILE
TRAIN = (OUT if PROFILE else DATA) / "train.txt"
WIDTH = 3
KEEP = 3
CAP = 4
START = "<start>"
END = "<end>"
type Words = tuple[str, ...]
type Pair = tuple[Words, Words]
type Observation = tuple[str, Words, Words, str]


def sentences() -> Iterator[Words]:
    """Read the sole input to discovery. Intern strings to reduce memory."""
    with TRAIN.open(encoding="utf-8") as stream:
        for line in stream:
            yield tuple(map(sys.intern, line.casefold().split()))


def minimal(options: Iterable[Words]) -> Iterator[Pair]:
    """Only count an exchange with no shared word at either end."""
    values = sorted(set(options))
    if len(values) > CAP:
        return
    for x, y in combinations(values, 2):
        if x[0] != y[0] and x[-1] != y[-1]:
            yield x, y


def column(rows: Iterable[tuple[Words, int]], start: int) -> Iterator[Observation]:
    """Hold the left position fixed while the right side can shift."""
    seen: dict[Words, Words | list[Words]] = {}
    for row, count in rows:
        if start >= len(row) or not row[start][0].isalpha():
            continue
        for n in range(1, min(WIDTH, len(row) - start, count - KEEP) + 1):
            if not row[start + n - 1][0].isalpha():
                break
            key = row[:start] + row[start + n :]
            part = row[start : start + n]
            old = seen.get(key)
            if old is None:
                seen[key] = part
            elif isinstance(old, tuple):
                if old != part:
                    seen[key] = [old, part]
            elif len(old) <= CAP and part not in old:
                old.append(part)
    for key, group in seen.items():
        if isinstance(group, list):
            left = key[start - 1] if start else START
            right = key[start] if start < len(key) else END
            for x, y in minimal(group):
                yield left, x, y, right


def discover(rows: Iterable[Words], *, report: bool = False) -> Counter[Observation]:
    """Keep the number of distinct complete frames shared by each pair."""
    entries = [(row, sum(w[0].isalpha() for w in row)) for row in rows]
    votes: Counter[Observation] = Counter()
    position = 0
    while entries:
        votes.update(column(entries, position))
        position += 1
        if report and (position < 25 or position % 50 == 0):
            print(position, len(entries), len(votes), flush=True)
        entries = [
            (row, count)
            for row, count in entries
            if len(row) > position and count > KEEP
        ]
    return votes


class Exchange(NamedTuple):
    """Both occupants, their shared frames, exposure counts and co-use."""

    x: Words
    y: Words
    frames: int
    first: int
    second: int
    together: int

    def flip(self) -> Exchange:
        """Put the original right-hand occupant first."""
        return Exchange(
            self.y, self.x, self.frames, self.second, self.first, self.together
        )


def compare(rows: Iterable[Words], votes: Counter[Pair]) -> Iterator[Exchange]:
    """Count occurrences and disjoint co-uses on the unlinked English rows."""
    alternatives: dict[Words, set[Words]] = defaultdict(set)
    for x, y in votes:
        alternatives[x].add(y)
        alternatives.setdefault(y, set())
    uses: Counter[Words] = Counter()
    joint: Counter[Pair] = Counter()
    for row in rows:
        spans: list[tuple[int, int, Words]] = []
        for i in range(len(row)):
            for j in range(i + 1, min(len(row), i + WIDTH) + 1):
                part = row[i:j]
                if part in alternatives:
                    uses[part] += 1
                    spans.append((i, j, part))
        shared: set[Pair] = set()
        for (_, j, a), (k, _, b) in combinations(spans, 2):
            if j <= k:
                if b in alternatives[a]:
                    shared.add((a, b))
                elif a in alternatives[b]:
                    shared.add((b, a))
        joint.update(shared)
    for x, y in sorted(votes):
        yield Exchange(x, y, votes[(x, y)], uses[x], uses[y], joint[(x, y)])


def write(pairs: Iterable[Exchange]) -> None:
    """Retain the evidence used by completion separately from any test answers."""
    with (OUT / "pairs.tsv").open("w", encoding="utf-8") as f:
        print("x", "y", "frames", "first", "second", "together", sep="\t", file=f)
        for x, y, *counts in pairs:
            print(" ".join(x), " ".join(y), *counts, sep="\t", file=f)


def read() -> Iterator[Exchange]:
    """Read exchanges once for any subsequent task."""
    with (OUT / "pairs.tsv").open(encoding="utf-8") as f:
        next(f)
        for line in f:
            x, y, frames, first, second, together = line.split("\t")
            yield Exchange(
                tuple(x.split()),
                tuple(y.split()),
                int(frames),
                int(first),
                int(second),
                int(together),
            )


def anchors() -> Iterator[tuple[Observation, int]]:
    """Recover the immediate ends of each exchange in the inventory."""
    with (OUT / "anchors.tsv").open(encoding="utf-8") as f:
        for line in f:
            left, x, y, right, count = line.split("\t")
            yield (left, tuple(x.split()), tuple(y.split()), right), int(count)


def main() -> None:
    """Store exchanges witnessed in at least three distinct frames."""
    OUT.mkdir(parents=True, exist_ok=True)
    details = discover(sentences(), report=True)
    votes: Counter[Pair] = Counter()
    for (_, x, y, _), count in details.items():
        votes[(x, y)] += count
    keep = Counter({key: count for key, count in votes.items() if count >= 3})
    print(len(votes), "distinct exchanges", len(keep), "repeated", flush=True)
    del votes
    with (OUT / "anchors.tsv").open("w", encoding="utf-8") as f:
        for (left, x, y, right), count in details.items():
            if (x, y) in keep:
                print(left, " ".join(x), " ".join(y), right, count, sep="\t", file=f)
    del details
    write(compare(sentences(), keep))


if __name__ == "__main__":
    main()
