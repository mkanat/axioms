"""Check the synthetic answers, polynomial witnesses and a shuffled control."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.compiler.functions import fit, model

if TYPE_CHECKING:
    from numpy.typing import NDArray

    type Matrix = NDArray[np.uint8]
    type Vector = NDArray[np.int64]


def replay(path: Path, folder: Path, data: bytes, matrix: Matrix) -> None:
    """Compare the direct packed reader to the source and verify all forced rows."""
    rows = cases.words(path)
    for p, a, b, sign in rows:
        x, y = model.read_rank(data, p, a), model.read_rank(data, p, b)
        if (x > y) - (x < y) != sign or x != matrix[(p, a)] or y != matrix[(p, b)]:
            raise ValueError((p, a, b))
    n = len(matrix)
    orders = np.fromfile(folder / "orders.bin", dtype="<u2").reshape(n, n - 1)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    for s, entries in enumerate(orders):
        ids = entries & 32767
        counts = np.bincount(ids, minlength=n)
        counts[s] += 1
        if len(counts) != n or not np.all(counts == 1):
            raise ValueError(f"Expected each alternative once at {s}")
        values = matrix[(s, ids)]
        if (
            np.any(values[1:] < values[:-1])
            or entries[0] >= 32768
            or not np.array_equal(values[1:] == values[:-1], entries[1:] >= 32768)
        ):
            raise ValueError(f"Incorrect decisions at {s}")
    print(
        "Verified",
        len(rows),
        "input decisions and",
        n * (n - 2),
        "adjacent comparisons",
    )


def square(x: Vector) -> int:
    """Sum squared residuals with 64-bit arithmetic for these bounded witnesses."""
    return int(x @ x)


def equation(
    source: int, graph: model.Model, left: Vector, right: Vector, y: Vector
) -> int:
    """Evaluate the quartic on a constructive witness and the supplied output row."""
    n, k = graph.n, graph.cap
    e = np.zeros(n, dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    e[source] = 1
    d = np.array(model.distances(graph.graph, source, k), dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    q = np.maximum(0, k - d)
    t = d[left] - d[right]
    c = np.maximum(0, 1 - t * t)
    # Each edge contributes to the count at its more distant endpoint.
    twice_count = np.zeros(n, dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    np.add.at(twice_count, left, t * (t + 1))
    np.add.at(twice_count, right, t * (t - 1))
    count = twice_count // 2
    h = np.maximum(0, d + k * (e + count) - k)
    # With the constructed one-hot e only this source's corrections contribute.
    expected = d.copy()
    for v, rank in graph.changes[source].items():
        expected[v] = rank
    return (
        (int(e.sum()) - 1) ** 2  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        + (int(e @ np.arange(n, dtype=np.int64)) - source) ** 2  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        + square(d * e)
        + square(d + q - k)
        + square(t * t + c - 1)
        + square(2 * d + 2 * k * e + k * twice_count - 2 * (k + h))
        + square(y - expected)
    )


def check_equation(graph: model.Model, matrix: Matrix) -> None:
    """Supply and check all output rows, including diagonal zeros."""
    edges = [(a, b) for a, row in enumerate(graph.graph) for b in row if a < b]
    left, right = np.array(edges, dtype=np.int64).T  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    for s, row in enumerate(matrix):
        y = row.astype(np.int64)
        if equation(s, graph, left, right, y) != 0:
            raise ValueError(f"Polynomial failed on row {s}")
        if s == 0:
            y[1] += 1
            if equation(s, graph, left, right, y) != 1:
                raise ValueError("Bad rank did not fail")
    print("Verified polynomial for all", len(matrix), "rows")


def check_indices(data: bytes, matrix: Matrix) -> None:
    """Check the scalar extension using a unit selector for each alternative."""
    n = len(matrix)
    packed = np.frombuffer(data, dtype=np.uint8, offset=model.HEADER.size)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    ids = np.arange(n, dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    start = 0
    for s, row in enumerate(matrix):
        b = ids[s + 1 :]
        j = ids[: len(b)]
        i = start + j
        z = 1 + ((packed[i // 2] >> (4 * (i % 2))) & 15)
        if (
            square(b - s - 1 - j)
            + square(2 * i - s * (2 * n - s - 1) - 2 * j)
            + square(z - row[b])
        ) != 0:
            raise ValueError(f"Invalid index or rank at row {s}")
        start += len(b)
    print("Checked", start, "scalar outputs")


def control(path: Path, matrix: Matrix, cap: int) -> None:
    """Keep CSV pairs fixed and permute all invented ranks with a fixed seed."""
    mask = np.triu(np.ones_like(matrix, dtype=np.bool_), k=1)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    for p, a, b, _ in cases.words(path):
        for v in (a, b):
            mask[(min(p, v), max(p, v))] = False
    if np.any(matrix[mask] == 1):
        raise ValueError("Control would change rank-one edges")
    predicted = fit.predict(matrix, cap)[mask]
    original = matrix[mask]
    print(
        "Missing pairs",
        len(original),
        "wrong before shuffling",
        np.count_nonzero(original != predicted),
    )
    rng = np.random.default_rng(4815)
    for _ in range(3):
        rng.shuffle(original)
        print("Wrong after shuffling", np.count_nonzero(original != predicted))


if __name__ == "__main__":
    source_path, directory = map(Path, sys.argv[1:])
    raw = (directory / "ranks.bin").read_bytes()
    table, limit = fit.load(raw)
    replay(source_path, directory, raw, table)
    check_equation(model.Model(directory / "function.xz"), table)
    check_indices(raw, table)
    control(source_path, table, limit)
