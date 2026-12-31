"""Turn aligned row pairs into explicit directions of change and counterevidence."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, Literal, NamedTuple

from ai.training.utterances.observe import OUT, records, workspace

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.completion.index import Index

type Cell = tuple[int, int, int, int, int]
type Key = tuple[int, int, int, int]
type Mode = Literal["after", "before", "distance"]
MODES: tuple[Mode, ...] = ("after", "before", "distance")


class Vote(NamedTuple):
    """A possible movement with its counts in both directions."""

    word: int
    count: int
    forward: int
    backward: int

    def symmetric(self) -> bool:
        """Check that changing both Masses back also wins a strict majority."""
        return 2 * self.count > self.backward


def cells(index: Index, path: Path, mode: Mode) -> Iterator[Cell]:
    """Treat x -> y as an origin, asking how u moved in the same alignment."""
    text = index.text
    starts = index.starts
    for a, b, first, second in records(path):
        left, right = (second, first) if mode == "before" else (first, second)
        i, j = starts[a], starts[b]
        x, y = text[i + left], text[j + left]
        if x == y:
            continue
        u, v = text[i + right], text[j + right]
        gap = right - left if mode == "distance" else 0
        # Count each pair once. The opposite direction uses the same votes.
        if x < y:
            yield x, y, u, v, gap
        else:
            yield y, x, v, u, gap


def decide(entries: Iterable[Cell]) -> Iterator[tuple[Key, Vote]]:
    """Require a repeated, strict majority. A Mass can also stay the same."""
    counts = Counter(entries)
    totals: Counter[Key] = Counter()
    for (x, y, u, v, d), n in counts.items():
        if n >= 2:
            totals[(x, y, u, d)] = 0
            totals[(y, x, v, d)] = 0
    for (x, y, u, v, d), n in counts.items():
        if (x, y, u, d) in totals:
            totals[(x, y, u, d)] += n
        if (y, x, v, d) in totals:
            totals[(y, x, v, d)] += n
    for (x, y, u, v, d), n in counts.items():
        if n >= 2:
            first, second = totals[(x, y, u, d)], totals[(y, x, v, d)]
            if 2 * n > first:
                yield (x, y, u, d), Vote(v, n, first, second)
            if 2 * n > second:
                yield (y, x, v, d), Vote(u, n, second, first)


def save(results: Iterable[tuple[Key, Vote]], mode: Mode, dest: Path) -> None:
    """Store the actual directions, votes and countervotes used in completion."""
    total: Counter[tuple[bool, bool]] = Counter()
    with (dest / f"{mode}.tsv").open("w", encoding="utf-8") as target:
        for key, vote in results:
            total[(vote.symmetric(), key[2] != vote.word)] += 1
            print(*key, *vote, sep="\t", file=target)
    print(mode, "(symmetric, changed)", dict(total), flush=True)


def write(index: Index, mode: Mode, dest: Path) -> None:
    """Gather and store the evidence for a single distance convention."""
    save(decide(cells(index, dest / "pairs", mode)), mode, dest)


def load(mode: Mode, dest: Path = OUT) -> dict[Key, Vote]:
    """Read the learned mappings without access to any held-out data."""
    table: dict[Key, Vote] = {}
    with (dest / f"{mode}.tsv").open(encoding="utf-8") as rows:
        for row in rows:
            x, y, u, d, v, n, f, b = map(int, row.split())
            table[(x, y, u, d)] = Vote(v, n, f, b)
    return table


if __name__ == "__main__":
    from ai.training.completion.index import Index

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--without-ck", action="store_true")
    options = parser.parse_args()
    data, folder = workspace(without_ck=options.without_ck)
    book = Index(data / "index")
    for name in MODES:
        if options.mode is None or name == options.mode:
            write(book, name, folder)
