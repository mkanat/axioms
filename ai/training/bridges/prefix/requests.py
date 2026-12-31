"""Find natural unfinished paragraphs where the last two Masses never met."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import partner
from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, Cells
from ai.training.completion.index import ROOT, Index
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.bridges.sets import Words

WORK = OUT / "prefix"


class Request(NamedTuple):
    """Keep the opening distinct from the positions scored later."""

    source: str
    row: int
    cut: int
    words: tuple[str, ...]
    group: int
    last: int
    earlier: str
    support: tuple[int, ...]
    actual: tuple[str, ...]


def starts(directory: Path, split: str) -> Iterator[tuple[int, str, list[str]]]:
    """Keep whole held-out books and ignore the overlap-screened works."""
    blocked = excluded(split) if directory == PG else set()
    with (
        (directory / f"{split}.txt").open(encoding="utf-8") as stream,
        (directory / f"{split}.ids").open(encoding="utf-8") as ids,
    ):
        for i, (book, line) in enumerate(zip(ids, stream, strict=True)):
            name = book.strip()
            if name not in blocked:
                yield i, name, line.casefold().split()


def seen(source: str, t: Index, groups: list[Words]) -> dict[str, dict[str, int]]:
    """Keep the signed position immediately preceding each of the four words."""
    cells = Cells(OUT, source, t)
    return {
        x: {w: n.count for w, n in cells.side(x, -1).items()}
        for g in groups
        for x in g.words
    }


def tasks(directory: Path, split: str, counts: Counter[str]) -> Iterator[Request]:
    """Use only the visible part and the two earlier sources for eligibility."""
    groups = read()
    lookup = {x: (n, j) for n, g in enumerate(groups) for j, x in enumerate(g.words)}
    a = seen("a", Index(TATOEBA / "index"), groups)
    b = seen("b", Index(PG / "index"), groups)
    for i, book, words in starts(directory, split):
        counts["paragraphs"] += 1
        counts["tokens"] += len(words)
        for p in range(3, len(words)):
            u, x = words[p - 1], words[p]
            if x not in lookup or not u.isalpha():
                continue
            counts["eligible"] += 1
            if u in a[x] or u in b[x]:
                continue
            n, j = lookup[x]
            g = groups[n]
            support = tuple(b[word].get(u, 0) for word in g.words)
            counts["new"] += 1
            counts["any"] += max(support) > 0
            counts["all"] += sum(v > 0 for v in support) == 3
            counts["partner"] += support[partner(g.winner, j)] > 0
            yield Request(
                book,
                i,
                p,
                tuple(words[max(p - 9, 0) : p + 1]),
                n,
                j,
                u,
                support,
                tuple(words[p + 1 : p + 13]),
            )


def source(name: str) -> Path:
    """Select only corpora with document IDs and normal paragraph boundaries."""
    if name not in {"pg19", "wiki", "brown"}:
        raise ValueError("Unknown source")
    return ROOT / name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="dev", choices=("dev", "test"))
    parser.add_argument("--corpus", default="pg19")
    args = parser.parse_args()
    counts: Counter[str] = Counter()
    selected = list(tasks(source(args.corpus), args.split, counts))
    print(dict(counts), len({x.words[-2:] for x in selected}))
