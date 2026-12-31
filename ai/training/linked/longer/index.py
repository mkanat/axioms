"""Merge the unlinked tables, then count every use of each exchanged form."""

from __future__ import annotations

import heapq
import itertools
import operator
import struct
import sys
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import digest
from ai.training.linked.longer.collect import MAX_WIDTH, OUT, RAW
from ai.training.rephrase.exchanges import sentences

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.linked.questions import Words

FORMS = OUT / "forms.tsv"
PAIRS = OUT / "pairs.dat"
PAIR = struct.Struct("<IIII")


def source(path: Path) -> Iterator[tuple[Words, Words, int, int]]:
    """Read the same order used when writing each file."""
    with path.open(encoding="utf-8") as data:
        for line in data:
            a, b, d, n = line.split("\t")
            yield (
                tuple(map(sys.intern, a.split())),
                tuple(map(sys.intern, b.split())),
                int(d),
                int(n),
            )


def merged(paths: Iterable[Path]) -> Iterator[tuple[Words, Words, int, int]]:
    """Combine counts per unordered pair."""
    records = heapq.merge(*(source(p) for p in paths))
    for (x, y), rows in itertools.groupby(records, key=operator.itemgetter(slice(2))):
        total = narrow = 0
        for _, _, flag, count in rows:
            total += count
            narrow += flag * count
        yield x, y, total, narrow


def indexed() -> Iterator[tuple[int, int, int, int]]:
    """Recover integer indices and counts."""
    with PAIRS.open("rb") as data:
        while chunk := data.read(65536 * PAIR.size):
            yield from PAIR.iter_unpack(chunk)


def uses(inventory: dict[Words, int], rows: Iterable[Words]) -> list[int]:
    """Count all occurrences for each length, including repeated texts."""
    counts = [0] * len(inventory)
    for row in rows:
        for i in range(len(row)):
            for j in range(i + 1, min(len(row), i + MAX_WIDTH) + 1):
                if not row[j - 1][0].isalpha():
                    break
                uid = inventory.get(row[i:j])
                if uid is not None:
                    counts[uid] += 1
    return counts


def build() -> None:
    """Keep one line per distinct form and one fixed-size record per pair."""
    ids: dict[Words, int] = {}
    counts: Counter[int] = Counter()
    with PAIRS.open("wb") as data:
        for x, y, n, k in merged(sorted(RAW.glob("width-*.tsv"))):
            a = ids.setdefault(x, len(ids))
            b = ids.setdefault(y, len(ids))
            data.write(PAIR.pack(a, b, n, k))
            counts[min(n, 4)] += 1
    print("Counts", len(ids), counts, digest(PAIRS), flush=True)
    totals = uses(ids, sentences())
    with FORMS.open("w", encoding="utf-8") as data:
        for words, n in zip(ids, totals, strict=True):
            print(" ".join(words), n, sep="\t", file=data)
    print("Forms", len(ids), digest(FORMS))


if __name__ == "__main__":
    build()
