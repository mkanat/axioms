"""Look for a whole Mass that repeats one letter of each member of a Collection."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

WORK = ROOT / "initials"
LETTERS = (1, -1, 2, -2)
DISTANCES = range(4)


class Shape(NamedTuple):
    """Select a neighboring Collection and a letter column inside its members."""

    case: str
    side: int
    gap: int
    letter: int
    order: int


def stack(row: list[str], position: int) -> str:
    """Make one column per word, even when there is no such letter."""
    idx = position - 1 if position > 0 else position
    return "".join(
        w[idx].lower()
        if w.isascii() and w.isalpha() and len(w) >= abs(position)
        else "_"
        for w in row
    )


def pattern(x: str) -> str:
    """Keep case separate from which letters match."""
    if x.islower():
        return "lower"
    if x.isupper():
        return "upper"
    if x.istitle():
        return "title"
    return "mixed"


def align(row: list[str]) -> Iterator[tuple[Shape, int]]:
    """Test order and position on either side, without crossing either boundary."""
    columns = [(i, stack(row, i)) for i in LETTERS]
    for p, x in enumerate(row):
        n = len(x)
        if not (3 <= n <= 7 and x.isascii() and x.isalpha()):
            continue
        direct = x.lower()
        reverse = direct[::-1]
        case = pattern(x)
        for side in (-1, 1):
            offset = p - n if side < 0 else p + 1
            for gap in DISTANCES:
                start = offset + side * gap
                if start < 0 or start + n > len(row):
                    break
                for i, s in columns:
                    if s.startswith(direct, start):
                        yield Shape(case, side, gap, i, 1), p
                    if s.startswith(reverse, start):
                        yield Shape(case, side, gap, i, -1), p


def observations(rows: Iterable[list[str]]) -> Counter[Shape]:
    """Report support both before and after deduplicating the short spellings."""
    seen: dict[Shape, set[str]] = defaultdict(set)
    count: Counter[Shape] = Counter()
    neighbors: dict[Shape, Counter[tuple[str, str]]] = defaultdict(Counter)
    letters: dict[Shape, Counter[int]] = defaultdict(Counter)
    total = 0
    masses = 0
    for row in rows:
        total += 1
        masses += len(row)
        if len(row) < 4:
            continue
        for shape, p in align(row):
            word = row[p]
            left = row[p - 1] if p else ""
            right = row[p + 1] if p + 1 < len(row) else ""
            count[shape] += 1
            seen[shape].add(word)
            letters[shape][len(word)] += 1
            neighbors[shape][(left, right)] += 1
    print(total, "paragraphs", masses, "tokens")
    distinct = Counter({m: len(names) for m, names in seen.items()})
    for m, size in sorted(distinct.items(), key=lambda v: (-v[1], v[0])):
        print(
            *m,
            size,
            count[m],
            dict(sorted(letters[m].items())),
            neighbors[m].most_common(3),
        )
    return distinct


def subset(stride: int, offset: int) -> Iterator[list[str]]:
    """Use document numbers in training order and retain their paragraph breaks."""
    articles = Articles("train")
    for i in range(offset, len(articles), stride):
        for row in articles.paragraphs(articles.at(i)):
            yield row.split()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stride", type=int, default=101)
    parser.add_argument("--offset", type=int, default=0)
    args = parser.parse_args()
    observations(subset(args.stride, args.offset))
