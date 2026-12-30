"""Prepare the generation-only data for the two-function experiment."""

from __future__ import annotations

import struct
import sys
from pathlib import Path

from ai.inference.experiments.algorithms import cases


def main(path: Path, target: Path) -> None:
    """Write a hidden boolean label and the original individual decisions."""
    words = Path("tmp/word-ranks/words.txt").read_text(encoding="utf-8").splitlines()
    rows = cases.words(path)
    if len(words) != 6119 or len(rows) != 34691:
        raise ValueError("Expected original words and decisions")
    with target.open("wb") as f:
        f.write(bytes(len(word) <= 6 for word in words))
        for row in rows:
            f.write(struct.pack("<HHHb", *row))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
