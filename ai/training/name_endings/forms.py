"""Keep the observable letter forms alongside the folded training positions."""

from __future__ import annotations

import argparse
import mmap
from pathlib import Path

from ai.training.completion.index import ROOT, Index

SOURCE = ROOT / "structured"
OUT = ROOT / "name_endings"
UPPER = 2
LOWER = 1
OTHER = 0


def form(word: str) -> int:
    """Treat punctuation and nonalphabetic Masses separately."""
    if not word.isalpha():
        return OTHER
    return UPPER if word[0].isupper() else LOWER


def encode(source: Path, index: Index, target: Path) -> None:
    """Record one byte at each position of the existing index."""
    target.parent.mkdir(exist_ok=True, parents=True)
    with source.open(encoding="utf-8") as rows, target.open("wb") as sink:
        sink.write(b"\0" * index.starts[0])
        count = 0
        for count, line in enumerate(rows, 1):
            words = line.split()
            if len(words) + 1 != index.starts[count] - index.starts[count - 1]:
                raise ValueError("Index and training lines disagree")
            block = bytearray(map(form, words))
            block.append(OTHER)
            sink.write(block)
        if count != len(index.starts) - 1 or sink.tell() != len(index.text):
            raise ValueError("Training length changed")


def read(path: Path) -> mmap.mmap:
    """Open the aligned letter forms read-only."""
    with path.open("rb") as data:
        return mmap.mmap(data.fileno(), 0, access=mmap.ACCESS_READ)


def main() -> None:
    """Prepare training forms once per corpus."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    encode(args.source / "train.txt", Index(args.source / "index"), args.out / "forms")


if __name__ == "__main__":
    main()
