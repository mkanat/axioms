"""Extract a graph and exact corrections from just the packed integer list."""

from __future__ import annotations

import lzma
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.algorithms.compiler.functions import model

if TYPE_CHECKING:
    from numpy.typing import NDArray

    type Matrix = NDArray[np.uint8]


def load(data: bytes) -> tuple[Matrix, int]:
    """Read the four-bit table, with the low nibble first."""
    magic, n, cap, width = model.header(data)
    if (magic, width) != (b"SR01", 4):
        raise ValueError("Expected the four-bit word table")
    values = np.frombuffer(data, dtype=np.uint8, offset=model.HEADER.size)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    ranks = np.empty(2 * len(values), dtype=np.uint8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    ranks[::2] = (values & 15) + 1
    ranks[1::2] = (values >> 4) + 1
    matrix = np.zeros((n, n), dtype=np.uint8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    start = 0
    for a in range(n):
        stop = start + n - a - 1
        matrix[a, a + 1 :] = matrix[a + 1 :, a] = ranks[start:stop]
        start = stop
    if start != len(ranks) - 1 or ranks[-1] != 1:
        raise ValueError("Wrong size or padding")
    return matrix, cap


def predict(matrix: Matrix, cap: int) -> Matrix:
    """Use only rank-one pairs and the maximum rank to predict the full table."""
    graph = [np.flatnonzero(row == 1).tolist() for row in matrix]
    result = np.empty_like(matrix)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    for a in range(len(matrix)):
        result[a] = model.distances(graph, a, cap)
    return result


def encode(matrix: Matrix, predicted: Matrix, cap: int) -> bytes:
    """Save rank-one pairs and exceptions in increasing key order within rank."""
    n = len(matrix)
    records = np.triu(np.where((matrix == 1) | (matrix != predicted), matrix, 0), k=1)
    raw = bytearray(model.HEADER.pack(b"SG01", n, cap, (cap - 1).bit_length()))
    for value in range(1, cap + 1):
        keys = np.flatnonzero(records == value)
        raw.extend(len(keys).to_bytes(4, "little"))
        raw.extend(np.diff(keys, prepend=0).astype("<u4").tobytes())  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    print("Stored pairs", np.count_nonzero(records), "uncompressed bytes", len(raw))
    return lzma.compress(bytes(raw), preset=7)


def fit(folder: Path) -> None:
    """Fit without looking at the words, their IDs in the CSV or the decisions."""
    data = (folder / "ranks.bin").read_bytes()
    matrix, cap = load(data)
    predicted = predict(matrix, cap)
    print("Corrections", np.count_nonzero(matrix != predicted) // 2)
    packed = encode(matrix, predicted, cap)
    (folder / "function.xz").write_bytes(packed)
    print("Packed table", len(data), "function", len(packed))
    archive = lzma.compress(data, preset=6)
    print("Direct xz", len(archive))
    (folder / "ranks.bin.xz").write_bytes(archive)


if __name__ == "__main__":
    fit(Path(sys.argv[1]))
