"""Check joint observations directly, then against smaller and contiguous sets."""

from __future__ import annotations

import argparse
from array import array
from collections import defaultdict
from itertools import combinations
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import STEP, UNAVAILABLE, numbers
from ai.training.prose.overlap.collections.run import GROUP, LINK
from ai.training.prose.overlap.depth.run import layout
from ai.training.prose.overlap.pairs.audit import read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def pilot(training: Path, source: Path, work: Path, n: int) -> None:
    """Exhaust all starts matching the first Mass, including absent queries."""
    name = "orders" if n == 6 else "cross"
    train = numbers(training)
    postings: dict[int, list[int]] = defaultdict(list)
    for i, x in enumerate(train):
        if x:
            postings[x].append(i)
    shapes = [s for k in (4, 5, 6) for s in layout(n, k)]
    records = read(Struct(f"<{n}I"), source / name)
    results = read(Struct(f"<{len(shapes)}I"), work / name)
    count = 0
    for words, starts in zip(records, results, strict=True):
        for s, first in zip(shapes, starts, strict=True):
            d = s[-1] - s[0]
            hit = next(
                (
                    pos
                    for pos in postings[words[s[0]]]
                    if pos + d < len(train)
                    and 0 not in train[pos : pos + d + 1]
                    and all(train[pos + j - s[0]] == words[j] for j in s)
                ),
                0,
            )
            if hit != first:
                raise ValueError("Pilot first occurrence differs")
            count += 1
    print(name, "pilot rechecked", count)


def check(training: Path, source: Path, work: Path, n: int) -> None:
    """Check every positive joint reading and all its eligible subsets."""
    name = "orders" if n == 6 else "cross"
    triples = Struct("<I" if n == 6 else "<Q")
    triple_rows = read(triples, source / (name + ".cells"))
    queries = numbers(work / name)
    indexes = [s for size in (4, 5, 6) for s in layout(n, size)]
    known = {s: i for i, s in enumerate(layout(n, 3))}
    required = [
        sum(1 << known[q] for q in combinations(s, 3) if q in known) for s in indexes
    ]
    subsets = [
        [indexes.index(q) for q in combinations(s, len(s) - 1) if q in indexes]
        for s in indexes
    ]
    stride = len(indexes)
    size = training.stat().st_size // 4
    bins = [array("Q") for _ in range(0, size, STEP)]
    for row, (observed,) in zip(
        range(0, len(queries), stride), triple_rows, strict=True
    ):
        for bit, pos in enumerate(queries[row : row + stride]):
            if pos:
                if observed & required[bit] != required[bit] or any(
                    not queries[row + q] for q in subsets[bit]
                ):
                    raise ValueError("A positive reading has an absent subset")
                bins[pos // STEP].append((pos << 32) | (row + bit))
    if len(queries) * n * 4 != (source / name).stat().st_size * stride:
        raise ValueError("Incomplete cell table")
    confirm(training, source / name, indexes, bins, n)
    print(name, "verified", sum(map(len, bins)), "of", len(queries))


def confirm(
    training: Path,
    source: Path,
    indexes: list[tuple[int, ...]],
    bins: list[array[int]],
    n: int,
) -> None:
    """Read the aligned positions in sequential blocks of training text."""
    words = numbers(source)
    stride = len(indexes)
    with training.open("rb") as stream:
        for i, items in enumerate(bins):
            if not items:
                continue
            lo = i * STEP
            stream.seek(lo * 4)
            text = memoryview(stream.read(4 * (STEP + 5))).cast("I")
            for item in items:
                pos = (item >> 32) - lo
                row, bit = divmod(item & UNAVAILABLE, stride)
                locations = indexes[bit]
                if 0 in text[pos : pos + locations[-1] - locations[0] + 1] or any(
                    text[pos + q - locations[0]] != words[row * n + q]
                    for q in locations
                ):
                    raise ValueError("Inconsistent training witness")


def cuts(source: Path, n: int) -> Iterator[tuple[int, int, int]]:
    """Yield the answer index, stable prefix length and number of alternatives."""
    if n == 6:
        for request, _, _, num in read(GROUP, source / "groups"):
            yield request, 0, num
        return
    for k, a, b, *_ in read(LINK, source / "links"):
        yield a, 5, 1
        yield b, 5, 1
        yield b, k, 1
        yield a, k, 1


def literal(source: Path, work: Path, path: Path) -> None:
    """Compare contiguous readings, including absences, to independent widths."""
    widths = numbers(path / "one.widths")
    count = 0
    for n in (6, 10):
        table = numbers(work / ("orders" if n == 6 else "cross"))
        shapes = [s for size in (4, 5, 6) for s in layout(n, size)]
        tight = [(i, s) for i, s in enumerate(shapes) if s[-1] - s[0] + 1 == len(s)]
        start = 0
        for request, stable, num in cuts(source, n):
            for bit, s in tight:
                if n == 10 and 5 - s[0] > stable:
                    continue
                word = s[-1] + (1 if n == 6 else -4)
                if bool(table[start + bit]) != (widths[7 * request + word] >= len(s)):
                    raise ValueError("Contiguous decision disagrees")
                count += 1
            start += num * len(shapes)
        if start != len(table):
            raise ValueError("Unexpected records")
    print("contiguous decisions", count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    base = root / "prose" / "overlap"
    observed_path = base / "collections" / args.split
    output = base / "depth" / args.split
    if args.literal:
        literal(observed_path, output, base / "pairs" / args.split)
    else:
        for length in (6, 10):
            train_path = root / "links" / "index" / "text"
            if args.pilot:
                pilot(train_path, observed_path, output, length)
            check(train_path, observed_path, output, length)
