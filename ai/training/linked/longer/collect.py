"""Record longer exchanges from matching endpoints in unlinked English rows."""

from __future__ import annotations

import itertools
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.linked.questions import OUT as PARENT
from ai.training.rephrase.exchanges import sentences

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.linked.questions import Words


OUT = PARENT / "longer"
RAW = OUT / "parts"
MAX_WIDTH = 8
MIN_REST = 2
CAP = 8


class Record(NamedTuple):
    """A row, a mask of its non-words and the number of words we can remove."""

    words: Words
    mask: int
    spare: int


def grouped(rows: Iterable[Words]) -> dict[int, list[Record]]:
    """Group by total width to bound memory without restricting the cut position."""
    buckets: dict[int, list[Record]] = defaultdict(list)
    for row in rows:
        mask = sum(1 << i for i, w in enumerate(row) if not w[0].isalpha())
        removable = len(row) - mask.bit_count() - MIN_REST
        if removable > 0:
            buckets[len(row)].append(Record(row, mask, removable))
    return buckets


class Slot(NamedTuple):
    """One distinct pair of forms in a shared frame."""

    x: Words
    y: Words
    narrow: bool


def column(
    groups: dict[int, list[Record]], remainder: int, start: int
) -> Iterator[Slot]:
    """Count a frame once, allowing both forms to vary in length."""
    options: dict[Words, Words | list[Words]] = {}
    for width in range(1, MAX_WIDTH + 1):
        mask = ((1 << width) - 1) << start
        stop = start + width
        for row, bad, spare in groups.get(remainder + width, ()):
            if width > spare or (bad & mask):
                continue
            rest = row[:start] + row[stop:]
            known = options.get(rest)
            if known is None:
                options[rest] = row[start:stop]
            elif isinstance(known, tuple):
                part = row[start:stop]
                if known != part:
                    options[rest] = [known, part]
            elif len(known) <= CAP:
                part = row[start:stop]
                if part not in known:
                    known.append(part)
    for frame, forms in options.items():
        if isinstance(forms, tuple) or len(forms) > CAP:
            continue
        narrow = len(forms) <= 4 and sum(w[0].isalpha() for w in frame) >= 3
        for x, y in itertools.combinations(sorted(forms), 2):
            if x[0] != y[0] and x[-1] != y[-1]:
                yield Slot(x, y, narrow)


def discover(groups: dict[int, list[Record]]) -> None:
    """Keep one raw table per remainder width."""
    RAW.mkdir(parents=True, exist_ok=True)
    count = 0
    for remainder in range(MIN_REST, max(groups)):
        seen: Counter[Slot] = Counter()
        for i in range(remainder + 1):
            seen.update(column(groups, remainder, i))
        if not seen:
            continue
        path = RAW / f"width-{remainder:04d}.tsv"
        with path.open("w", encoding="utf-8") as stream:
            for (x, y, narrow), n in sorted(seen.items()):
                print(" ".join(x), " ".join(y), int(narrow), n, sep="\t", file=stream)
        count += seen.total()
        print(remainder, len(seen), seen.total(), count, flush=True)


if __name__ == "__main__":
    discover(grouped(sentences()))
