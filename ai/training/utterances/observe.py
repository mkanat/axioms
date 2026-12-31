"""Record when a change at one position accompanies another change or no change."""

from __future__ import annotations

import argparse
from array import array
from contextlib import ExitStack
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.completion.build_large import audit
from ai.training.completion.index import ROOT, Index, build

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

DATA = ROOT / "tatoeba"
OUT = ROOT / "utterances"
MAX_WORDS = 12
MARKS = (".", "!", "?")
MAX_ROWS = 8
type Words = tuple[int, ...]
type Example = tuple[int, Words]


def workspace(*, without_ck: bool) -> tuple[Path, Path]:
    """Separate the owner exclusion run from the full training set."""
    return (OUT / "others", OUT / "others") if without_ck else (DATA, OUT)


def exclude(destination: Path) -> None:
    """Remove all train rows credited to the most prolific contributor."""
    names = ("train.txt", "train.owners", "train.ids", "train.groups")
    with ExitStack() as stack:
        inputs = [
            stack.enter_context((DATA / name).open(encoding="utf-8")) for name in names
        ]
        outputs = [
            stack.enter_context((destination / name).open("w", encoding="utf-8"))
            for name in names
        ]
        for fields in zip(*inputs, strict=True):
            if fields[1].strip() != "CK":
                for value, stream in zip(fields, outputs, strict=True):
                    stream.write(value)


def simple(index: Index, size: int) -> list[Example]:
    """Keep one instance of each case-folded row of this length through its mark."""
    seen: dict[Words, int] = {}
    marks = {index.ids[m] for m in MARKS if m in index.ids}
    letters = [bool(x) and x[0].isalnum() for x in index.words]
    for n, begin in enumerate(index.starts[:-1]):
        if index.starts[n + 1] - begin != size + 2:
            continue
        if index.text[begin + size] not in marks:
            continue
        row = tuple(index.text[begin : begin + size + 1])
        if all(letters[w] for w in row[:-1]):
            seen.setdefault(row, n)
    return [(n, row) for row, n in seen.items()]


def witnesses(rows: list[Example], left: int, right: int) -> Iterator[tuple[int, int]]:
    """Find row pairs agreeing on every Mass outside the two specified positions."""
    groups: dict[Words, int | list[int]] = {}
    for p, (_, row) in enumerate(rows):
        key = row[:left] + row[left + 1 : right] + row[right + 1 :]
        found = groups.get(key)
        if found is None:
            groups[key] = p
        elif isinstance(found, int):
            groups[key] = [found, p]
        elif len(found) <= MAX_ROWS:
            found.append(p)
    for group in groups.values():
        if isinstance(group, list) and len(group) <= MAX_ROWS:
            for a, b in combinations(group, 2):
                yield rows[a][0], rows[b][0]


def observe(index: Index, destination: Path) -> None:
    """Save row numbers and positions so every vote has two witnesses."""
    with destination.open("wb") as stream:
        for size in range(4, MAX_WORDS + 1):
            rows = simple(index, size)
            pairs = 0
            for left, right in combinations(range(size), 2):
                records: array[int] = array("I")
                for a, b in witnesses(rows, left, right):
                    records.extend((a, b, left, right))
                records.tofile(stream)
                pairs += len(records) // 4
            print(size, len(rows), "rows", pairs, "pairs", flush=True)


def records(source: Path) -> Iterator[tuple[int, int, int, int]]:
    """Read one row pair and two offsets at a time."""
    chunk = 4 * 1024 * 1024
    with source.open("rb") as stream:
        while data := stream.read(chunk):
            items: Sequence[int] = memoryview(data).cast("I")
            it = iter(items)
            yield from zip(it, it, it, it, strict=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Build the shared index.")
    parser.add_argument("--without-ck", action="store_true")
    args = parser.parse_args()
    data, dest = workspace(without_ck=args.without_ck)
    dest.mkdir(exist_ok=True, parents=True)
    if args.build:
        if args.without_ck:
            exclude(dest)
        build(data / "train.txt", data / "index")
    book = Index(data / "index")
    audit(book)
    observe(book, dest / "pairs")
