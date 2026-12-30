"""Query or regenerate the synthetic word ranks using only standard Python."""

from __future__ import annotations

import lzma
import struct
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

HEADER = struct.Struct("<4sIBB")


def header(data: bytes) -> tuple[bytes, int, int, int]:
    """Read the magic, word count, disconnected rank and bit width."""
    return data[:4], int.from_bytes(data[4:8], "little"), data[8], data[9]


def distances(graph: list[list[int]], source: int, cap: int) -> bytearray:
    """Count links from the source, using cap for unreachable destinations."""
    result = bytearray([cap]) * len(graph)
    result[source] = 0
    queue = deque([source])
    while queue:
        u = queue.popleft()
        step = result[u] + 1
        for v in graph[u]:
            if result[v] == cap and step < cap:
                queue.append(v)
                result[v] = step
    return result


def _pack(data: bytes, width: int) -> bytes:
    """Pack positive ranks minus one into a little-endian bit stream."""
    packed = bytearray()
    buffer = bits = 0
    for value in data:
        buffer |= (value - 1) << bits
        bits += width
        if bits >= 8:
            packed.append(buffer & 255)
            buffer >>= 8
            bits -= 8
    if bits:
        packed.append(buffer)
    return bytes(packed)


class Model:
    """An undirected graph and symmetric corrections to its path lengths."""

    def __init__(self, path: Path) -> None:
        """Decode the graph and per-rank gap lists."""
        raw = lzma.decompress(path.read_bytes())
        magic, self.n, self.cap, self.width = header(raw)
        if magic != b"SG01":
            raise ValueError("Expected a word graph")
        self.graph: list[list[int]] = [[] for _ in range(self.n)]
        self.changes: list[dict[int, int]] = [{} for _ in range(self.n)]
        pos = HEADER.size
        for value in range(1, self.cap + 1):
            size = int.from_bytes(raw[pos : pos + 4], "little")
            pos += 4
            key = 0
            for step in range(pos, pos + 4 * size, 4):
                gap = int.from_bytes(raw[step : step + 4], "little")
                key += gap
                a, b = divmod(key, self.n)
                if value == 1:
                    self.graph[a].append(b)
                    self.graph[b].append(a)
                else:
                    self.changes[a][b] = self.changes[b][a] = value
            pos += 4 * size
        if pos != len(raw):
            raise ValueError("Invalid graph length")

    @lru_cache(maxsize=16)  # ruff: ignore[cached-instance-method] - One model per command.
    def row(self, a: int) -> bytes:
        """Compute all ranks for one subject, caching recent rows."""
        row = distances(self.graph, a, self.cap)
        for b, value in self.changes[a].items():
            row[b] = value
        return bytes(row)

    def rank(self, a: int, b: int) -> int:
        """Return the rank for two zero-based word IDs."""
        if not (0 <= a < self.n and 0 <= b < self.n):
            raise IndexError((a, b))
        return self.row(a)[b]

    def regenerate(self, path: Path) -> None:
        """Produce the same rank file without the CSV or comparison stream."""
        ranks = bytearray()
        for a in range(self.n):
            ranks.extend(self.row(a)[a + 1 :])
        path.write_bytes(
            HEADER.pack(b"SR01", self.n, self.cap, self.width)
            + _pack(bytes(ranks), self.width)
        )


def read_rank(data: bytes, a: int, b: int) -> int:
    """Look up a single pair directly in the packed table."""
    magic, n, _, width = header(data)
    if magic != b"SR01" or not (0 <= a < n and 0 <= b < n):
        raise ValueError("Expected two valid IDs and a rank file")
    if a == b:
        return 0
    a, b = sorted((a, b))
    index = a * (2 * n - a - 1) // 2 + b - a - 1
    offset, shift = divmod(width * index, 8)
    start = HEADER.size + offset
    return 1 + (
        (int.from_bytes(data[start : start + 2], "little") >> shift)
        & ((1 << width) - 1)
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    model = Model(folder / "function.xz")
    if len(sys.argv) == 3:
        model.regenerate(Path(sys.argv[2]))
    else:
        names = (folder / "words.txt").read_text(encoding="utf-8").splitlines()
        subject, first, second = (
            names.index(word.removesuffix("[1]")) for word in sys.argv[2:]
        )
        x, y = model.rank(subject, first), model.rank(subject, second)
        print("FIRST" if x < y else "SECOND" if y < x else "EQUAL", x, y)
