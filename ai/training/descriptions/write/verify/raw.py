"""Read both original training files and reassemble every recorded spelling."""

from __future__ import annotations

import argparse
import mmap
from array import array
from itertools import islice
from typing import TYPE_CHECKING

from ai.training.descriptions.write.verify.load import DATA, ROOT, Text

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


class Spelling:
    """Use compact byte offsets so all training spellings need not reside in Python."""

    def __init__(self, index: Path) -> None:
        """Map one vocabulary file, preserving its initial empty line."""
        with (index / "words").open("rb") as f:
            self.data = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            self.starts: array[int] = array("I", [0])
            for word in f:
                self.starts.append(self.starts[-1] + len(word))
        if self.data[:1] != b"\n" or self.data[-1:] != b"\n":
            raise ValueError("Invalid vocabulary boundary")
        self.high = 0

    def verify(self, codes: Iterable[int], expected: str) -> None:
        """Reassemble a row by reading each vocabulary entry by number."""
        row = []
        starts = self.starts
        data = self.data
        high = self.high
        for w in codes:
            if not w or w > high + 1:
                raise ValueError("Unexpected word number")
            high = max(high, w)
            row.append(data[starts[w] : starts[w + 1] - 1])
        if b" ".join(row).decode("utf-8") != expected:
            raise ValueError("Different spellings")
        self.high = high


def unique(path: Path) -> None:
    """Compare actual vocabulary bytes in small groups. Equal strings share a group."""
    with path.open("rb") as words:
        for block in range(8):
            words.seek(0)
            seen = set()
            for line in words:
                if hash(line) % 8 != block:
                    continue
                if line in seen:
                    raise ValueError("Repeated spelling")
                seen.add(line)


def verify(index: Path, *, rehearsal: bool, base: Path = DATA) -> dict[str, int]:
    """Compare excluded and eligible articles including both End markers."""
    unique(index / "words")
    words = Spelling(index)
    long = Text(index / "source")
    short = Text(index / "short")
    rows = len(long.starts) - 1
    if len(short.starts) != rows + 1:
        raise ValueError("Mismatched page counts")
    total = eligible = 0
    for t in (long, short):
        if t.starts[0] != 2 or any(t.text[:2]) or t.starts[-1] != len(t.text):
            raise ValueError("Invalid initial or final boundary")
    with (
        (base / "train.first.txt").open(encoding="utf-8") as a,
        (base / "train.clean.txt").open(encoding="utf-8") as b,
    ):
        limit = rows if rehearsal else None
        for i, (left, right) in enumerate(islice(zip(a, b, strict=True), limit)):
            x = " ".join(left.casefold().split())
            y = " ".join(right.casefold().split())
            if x and y:
                eligible += 1
            else:
                x = y = ""
            for text, expected in ((long, x), (short, y)):
                begin, end = text.starts[i], text.starts[i + 1] - 1
                if begin > end or text.text[end]:
                    raise ValueError(f"Invalid End at {i}")
                try:
                    words.verify(text.text[begin:end], expected)
                except ValueError as error:
                    error.add_note(f"article ordinal {i}")
                    raise
            total += 1
    if total != rows or words.high + 2 != len(words.starts):
        raise ValueError("Incomplete input or unreachable vocabulary")
    return {
        "articles": total,
        "eligible": eligible,
        "prose": len(long.text) - rows - 2,
        "short": len(short.text) - rows - 2,
        "spellings": words.high,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    result = verify(ROOT / ("pilot" if pilot else "") / "index", rehearsal=pilot)
    for key, count in result.items():
        print(key, count)
    print("All positions, spellings and row boundaries agree.")
