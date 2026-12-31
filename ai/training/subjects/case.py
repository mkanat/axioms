"""Count the two initial letter forms away from Start in Wikipedia leads."""

from __future__ import annotations

import argparse
from array import array
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from pathlib import Path


def tally(index: Index, source: Path) -> array[int]:
    """Record uppercase minus lowercase occurrences at interior positions."""
    counts = array("i", [0]) * len(index.words)
    with source.open(encoding="utf-8") as rows:
        for i, line in enumerate(rows):
            start, stop = index.starts[i : i + 2]
            words = line.split()
            if len(words) != stop - 1 - start:
                raise ValueError("Text changed since index creation")
            ids = index.text[start : stop - 1]
            for j in range(1, len(words)):
                if words[j - 1] in {".", "!", "?"}:
                    continue
                letter = words[j][0]
                if letter.isupper():
                    counts[ids[j]] += 1
                elif letter.islower():
                    counts[ids[j]] -= 1
            if i and i % 500_000 == 0:
                print(i, flush=True)
    return counts


def read(folder: Path, size: int) -> array[int]:
    """Read one signed count per Mass in training order."""
    counts = array("i")
    with (folder / "interior").open("rb") as stream:
        counts.fromfile(stream, size)
    return counts


def write(folder: Path) -> None:
    """Save the interior counts alongside the source position index."""
    index = Index(folder / "index")
    counts = tally(index, folder / "train.txt")
    with (folder / "interior").open("wb") as stream:
        counts.tofile(stream)
    print("More uppercase", sum(n > 0 for n in counts), "of", len(counts) - 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["structured", "encyclopedia"])
    write(ROOT / parser.parse_args().source)
