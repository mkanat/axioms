"""Answer synthetic word questions from integer vectors with sparse corrections."""

from __future__ import annotations

import bisect
import lzma
import struct
import sys
from pathlib import Path

HEADER = struct.Struct("<4sIII")
CHANGE = struct.Struct("<IB")


class Model:
    """Read a frozen function without NumPy or the language model."""

    def __init__(self, path: Path) -> None:
        """Load the integer thresholds, word vectors and corrections."""
        data = lzma.decompress(path.read_bytes())
        magic, n, dim, count = HEADER.unpack_from(data)
        if magic != b"SV01":
            raise ValueError("Expected a vector function")
        self.n = int(n)
        self.thresholds = list(struct.unpack_from(f"<{count}i", data, HEADER.size))
        start = HEADER.size + 4 * count
        end = start + n * dim
        buf = memoryview(data).cast("b")
        self.vectors = [buf[p : p + dim] for p in range(start, end, dim)]
        self.corrections: dict[int, int] = {
            int(key): int(v) for key, v in CHANGE.iter_unpack(data[end:])
        }

    def rank(self, a: int, b: int) -> int:
        """Return a symmetric rank by comparing an integer dot product to cutoffs."""
        if not (0 <= a < self.n and 0 <= b < self.n):
            raise IndexError((a, b))
        if a == b:
            return 0
        if a > b:
            a, b = b, a
        override = self.corrections.get(a * self.n + b)
        if override is not None:
            return override
        score = sum(
            x * y for x, y in zip(self.vectors[a], self.vectors[b], strict=True)
        )
        return 1 + len(self.thresholds) - bisect.bisect_right(self.thresholds, score)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    names = (folder / "words.txt").read_text(encoding="utf-8").splitlines()
    subject, first, second = (
        names.index(label.removesuffix("[1]")) for label in sys.argv[2:]
    )
    model = Model(folder / "vectors.xz")
    x, y = model.rank(subject, first), model.rank(subject, second)
    print("FIRST" if x < y else "SECOND" if y < x else "EQUAL", x, y)
