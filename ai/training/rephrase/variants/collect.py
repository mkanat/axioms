"""Rebuild single-word exchanges while withholding complete linked components."""

from __future__ import annotations

import sys
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.rephrase.exchanges import (
    BASE,
    DATA,
    PROFILE,
    compare,
    discover,
    read,
)
from ai.training.rephrase.run import capitals

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.exchanges import Exchange, Pair, Words

DEST = BASE / "variants"
FOLDS = range(5)
FULL = -1


class Counts(NamedTuple):
    """Shared frames, occurrences on both sides, and joint appearances."""

    shared: int
    uses: int
    together: int


def fold(group: str) -> int:
    """Keep linked texts and duplicate word sequences together."""
    return number("variants:" + group.strip()) % len(FOLDS)


def text(parts: bytes, held: int) -> Iterator[str]:
    """Omit the selected group partition before folding case."""
    with (DATA / "train.txt").open(encoding="utf-8") as lines:
        for line, part in zip(lines, parts, strict=True):
            if part != held:
                yield line


def rows(parts: bytes, held: int) -> Iterator[Words]:
    """Use interned words for the frame discovery pass."""
    for line in text(parts, held):
        yield tuple(map(sys.intern, line.casefold().split()))


def eligible(x: str, y: str) -> bool:
    """Require different beginnings and at least three letters per side."""
    return min(len(x), len(y)) >= 3 and x.isalpha() and y.isalpha() and x[:3] != y[:3]


def distinct(x: Words, y: Words) -> bool:
    """Restrict to two single words."""
    return len(x) == len(y) == 1 and eligible(x[0], y[0])


def build(parts: bytes, held: int) -> Iterator[Exchange]:
    """Keep the original occupancy restrictions, including longer competitors."""
    votes: Counter[Pair] = Counter()
    for (_, x, y, _), count in discover(rows(parts, held)).items():
        if distinct(x, y):
            votes[(x, y)] += count
    repeated = Counter({key: count for key, count in votes.items() if count >= 3})
    yield from compare(rows(parts, held), repeated)


def save(parts: bytes, held: int, pairs: Iterable[Exchange]) -> None:
    """Index absolute counts from each selection of training rows."""
    upper = capitals(text(parts, held))
    n = 0
    with (DEST / f"evidence{held}.tsv").open("w", encoding="utf-8") as out:
        for pair in pairs:
            if not distinct(pair.x, pair.y):
                continue
            x, y = pair.x[0], pair.y[0]
            if x in upper or y in upper:
                continue
            counts = Counts(pair.frames, pair.first + pair.second, pair.together)
            print(x, y, *counts, sep="\t", file=out)
            n += 1
    print("Held", held, "pairs", n, flush=True)


def evidence(held: int) -> Iterator[tuple[str, str, Counts]]:
    """Load only the saved counts for the current partition."""
    with (DEST / f"evidence{held}.tsv").open(encoding="utf-8") as stream:
        for row in stream:
            x, y, c, n, t = row.split()
            yield x, y, Counts(int(c), int(n), int(t))


def main() -> None:
    """Reuse the original full inventory and rebuild each smaller one."""
    if PROFILE:
        raise ValueError("Unset REPHRASE_TRAIN and prepare the full inventory first.")
    DEST.mkdir(exist_ok=True, parents=True)
    with (DATA / "train.groups").open(encoding="utf-8") as groups:
        parts = bytes(fold(group) for group in groups)
    print("Held rows", dict(sorted(Counter(parts).items())), flush=True)
    save(parts, FULL, read())
    for i in FOLDS:
        save(parts, i, build(parts, i))


if __name__ == "__main__":
    main()
