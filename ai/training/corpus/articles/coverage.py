"""Count how many held-out spellings and positions the article bodies add."""

from __future__ import annotations

from array import array
from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

type Counts = Counter[str]
LEVELS = (1, 2, 10, 100)


def observed(directories: Iterable[Path], targets: set[str]) -> Counts:
    """Map indices by spelling before adding counts across different vocabularies."""
    result: Counts = Counter()
    for directory in directories:
        offsets: array[int] = array("I")
        with (directory / "counts").open("rb") as source:
            offsets.frombytes(source.read())
        with (directory / "words").open(encoding="utf-8") as words:
            for line, (first, stop) in zip(words, pairwise(offsets), strict=True):
                w = line.removesuffix("\n")
                if w in targets:
                    result[w] += stop - first
    return result


def inventory(split: str) -> tuple[Counts, Counts]:
    """Separate the exact lead delivered earlier from every other paragraph."""
    a = Articles(split)
    first: Counts = Counter()
    rest: Counts = Counter()
    page = 0
    with (DEST / f"{split}.txt").open(encoding="utf-8") as source:
        for row, line in enumerate(source):
            if row == a.rows[page + 1]:
                page += 1
            dest = first if row == a.rows[page] else rest
            dest.update(line.casefold().split())
    if first.total() + rest.total() != a.amount[-1]:
        raise ValueError("Missing positions")
    return first, rest


def coverage(query: Counts, train: Counts, *, letters: bool) -> tuple[Counts, Counts]:
    """Count actual occurrences separately from distinct observed spellings."""
    types: Counts = Counter()
    positions: Counts = Counter()
    for word, n in query.items():
        if letters and not word.isalpha():
            continue
        k = train[word]
        types["all"] += 1
        positions["all"] += n
        for threshold in LEVELS:
            if k < threshold:
                break
            key = str(threshold)
            types[key] += 1
            positions[key] += n
    return types, positions


def main() -> None:
    """Measure exposure from the existing lead index and the full articles."""
    for split in ("dev", "test"):
        first, rest = inventory(split)
        all_rows = first + rest
        words = set(all_rows)
        leads = observed([encyclopedia.DEST / "index"], words)
        full = observed([s.directory for s in shards()], words)
        if any(leads[w] > full[w] for w in words):
            raise ValueError("A lead exposure has disappeared")
        for part, query in (("all", all_rows), ("lead", first), ("body", rest)):
            for name, train in (("leads", leads), ("articles", full)):
                for letters in (False, True):
                    types, positions = coverage(query, train, letters=letters)
                    print(
                        split,
                        part,
                        name,
                        "letters" if letters else "all",
                        "types",
                        dict(types),
                        "positions",
                        dict(positions),
                        flush=True,
                    )


if __name__ == "__main__":
    main()
