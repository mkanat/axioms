"""Enumerate the actual alternative occupants of one position in an utterance."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

TATOEBA = ROOT / "tatoeba"
OUT = ROOT / "bridges"
FRAMES = OUT / "frames.tsv"
type Row = tuple[int, ...]


class Frame(NamedTuple):
    """Record the cut, an example row number, and the available Masses."""

    cut: int
    row: int
    words: tuple[str, ...]


def groups(
    rows: Iterable[tuple[int, Row]], cut: int, keep: list[bool]
) -> Iterator[tuple[int, tuple[int, ...]]]:
    """Group by all positions except one, keeping at least two alternatives."""
    first: dict[Row, tuple[int, int]] = {}
    sets: dict[int, set[int]] = {}
    for i, row in rows:
        if cut >= len(row) or not keep[row[cut]]:
            continue
        context = row[:cut] + row[cut + 1 :]
        item = row[cut]
        other = first.get(context)
        if other is None:
            first[context] = (i, item)
        elif other[1] != item:
            if other[0] in sets:
                sets[other[0]].add(item)
            else:
                sets[other[0]] = {other[1], item}
    for i, ids in sets.items():
        yield i, tuple(sorted(ids))


def all_frames(lines: Iterable[str]) -> Iterator[Frame]:
    """Retain at least three letter-initial tokens outside the position."""
    vocab: dict[str, int] = {}
    rows = []
    for i, line in enumerate(lines):
        words = line.casefold().split()
        if sum(word[0].isalpha() for word in words) < 4:
            continue
        row = tuple(vocab.setdefault(word, len(vocab)) for word in words)
        rows.append((i, row))
    names = list(vocab)
    ok = [t[0].isalpha() for t in names]
    j = 0
    while rows:
        for i, ids in groups(rows, j, ok):
            yield Frame(j, i, tuple(sorted(names[x] for x in ids)))
        j += 1
        rows = [(i, row) for i, row in rows if len(row) > j]


def create() -> None:
    """Write a local training table for the later comparisons."""
    OUT.mkdir(exist_ok=True, parents=True)
    sizes: Counter[int] = Counter()
    with (
        (TATOEBA / "train.txt").open(encoding="utf-8") as lines,
        FRAMES.open("w", encoding="utf-8") as stream,
    ):
        for j, i, words in all_frames(lines):
            sizes[len(words)] += 1
            stream.write(f"{j}\t{i}\t" + "\t".join(words) + "\n")
    print("Shared frames", sizes.total(), sizes.most_common(24), max(sizes))


def frames() -> Iterator[Frame]:
    """Read alternatives without opening any links or nontraining utterances."""
    with FRAMES.open(encoding="utf-8") as f:
        for line in f:
            j, i, *words = line.split()
            yield Frame(int(j), int(i), tuple(words))


def canonical(masses: Sequence[str]) -> tuple[str, ...]:
    """Keep only longer simple letter spellings for the primary comparison."""
    return tuple(w for w in masses if w.isascii() and w.isalpha() and len(w) >= 3)


def inspect() -> None:
    """Estimate supplies of independently usable choices."""
    any_four = set()
    frequencies: Counter[str] = Counter()
    sizes: Counter[int] = Counter()
    for _, _, words in frames():
        eligible = canonical(words)
        sizes[len(eligible)] += 1
        if 4 <= len(eligible) <= 12:
            any_four.add(eligible)
            frequencies.update(eligible)
    print(
        "distinct",
        len(any_four),
        "words",
        len(frequencies),
        "cases",
        sizes.most_common(14),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    if parser.parse_args().build:
        create()
    inspect()
