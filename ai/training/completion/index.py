"""Index occurrences by their last three Masses for fast alignment."""

from __future__ import annotations

import argparse
import mmap
from array import array
from bisect import bisect_left, bisect_right
from itertools import accumulate
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

ROOT = Path("tmp/symbols")
END = 0


def _read(path: Path) -> memoryview[int]:
    with path.open("rb") as stream:
        return memoryview(mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)).cast(
            "I"
        )


def build(source: Path, destination: Path) -> None:
    """Keep all positions, grouped by the Mass at zero. Never cross rows."""
    destination.mkdir(parents=True, exist_ok=True)
    vocabulary: dict[str, int] = {"": END}
    postings: list[array[int]] = [array("I")]
    text: array[int] = array("I", [END, END])
    starts: array[int] = array("I")
    with source.open(encoding="utf-8") as rows:
        for row in rows:
            starts.append(len(text))
            for word in row.casefold().split():
                code = vocabulary.setdefault(word, len(vocabulary))
                if code == len(postings):
                    postings.append(array("I"))
                postings[code].append(len(text))
                text.append(code)
            text.append(END)
    starts.append(len(text))
    stride = len(vocabulary)
    print(source, len(starts) - 1, "rows,", stride - 1, "Masses", flush=True)

    def key(pos: int) -> int:
        return text[pos - 1] * stride + text[pos - 2] if text[pos - 1] else 0

    counts = array("I", accumulate(map(len, postings), initial=0))
    (destination / "words").write_text("\n".join(vocabulary) + "\n", encoding="utf-8")
    for name, data in [("counts", counts), ("starts", starts), ("text", text)]:
        with (destination / name).open("wb") as stream:
            data.tofile(stream)
    with (destination / "positions").open("wb") as stream:
        for positions in postings:
            ordered = array("I", sorted(positions, key=key))
            ordered.tofile(stream)


class Index:
    """All row witnesses for a Collection that ends at a chosen origin."""

    def __init__(self, directory: Path) -> None:
        """Open the integer tables created by build."""
        self.words = (directory / "words").read_text(encoding="utf-8").splitlines()
        self.ids = {word: i for i, word in enumerate(self.words)}
        self.counts = _read(directory / "counts")
        self.starts = _read(directory / "starts")
        self.text = _read(directory / "text")
        self.positions = _read(directory / "positions")
        if self.counts[-1] != len(self.positions):
            raise ValueError("Incomplete position index")

    def encode(self, words: Sequence[str]) -> list[int]:
        """Unknown Masses are distinct from the end of a row."""
        return [self.ids.get(word.casefold(), -1) for word in words]

    def frequency(self, code: int) -> int:
        """Count observed occurrences."""
        return self.counts[code + 1] - self.counts[code] if code > 0 else 0

    def _key(self, pos: int) -> int:
        t = self.text
        return t[pos - 1] * len(self.words) + t[pos - 2] if t[pos - 1] else 0

    def witnesses(self, prefix: Sequence[int], width: int) -> Sequence[int]:
        """Return last positions of all matching suffixes of lengths 1 to 3."""
        if width > len(prefix) or width not in {1, 2, 3}:
            raise ValueError("Expected 1 to 3 known positions")
        last = prefix[-1]
        if min(prefix[-width:]) <= 0:
            return array("I")
        lo, hi = self.counts[last : last + 2]
        if width > 1:
            stride = len(self.words)
            start = stride * prefix[-2]
            if width == 3:
                start += prefix[-3]
            stop = start + (stride if width == 2 else 1)
            lo = bisect_left(self.positions, start, lo, hi, key=self._key)
            hi = bisect_left(self.positions, stop, lo, hi, key=self._key)
        return self.positions[lo:hi]

    def contains(self, words: Sequence[int]) -> bool:
        """Test whether any training row contains the entire sequence."""
        if not words or min(words) <= 0:
            return False
        if len(words) <= 3:
            return bool(self.witnesses(words, len(words)))
        # Choose the smallest witnessed triple projection. This is only a
        # lookup optimization. Membership still requires the entire sequence.
        start, witnesses = min(
            ((i, self.witnesses(words[i : i + 3], 3)) for i in range(len(words) - 2)),
            key=lambda item: len(item[1]),
        )
        query = array("I", words)
        for pos in witnesses:
            begin = pos - start - 2
            if begin >= 0 and self.text[begin : begin + len(words)] == query:
                return True
        return False

    def row(self, pos: int) -> int:
        """Recover provenance, including repeated Masses within a row."""
        return bisect_right(self.starts, pos) - 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["brown", "books", "wiki"])
    folder = ROOT / parser.parse_args().corpus
    build(folder / "train.txt", folder / "index")
