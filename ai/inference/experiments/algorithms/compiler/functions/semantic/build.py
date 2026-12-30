"""Complete the word decisions with symmetric scores from quantized vectors."""

from __future__ import annotations

import csv
import lzma
import struct
import sys
from collections import defaultdict
from graphlib import TopologicalSorter
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.algorithms import cases, chains
from ai.inference.experiments.algorithms.compiler.functions import check, fit, generate
from ai.inference.experiments.algorithms.compiler.functions.semantic import reader

if TYPE_CHECKING:
    from numpy.typing import NDArray

    type Vectors = NDArray[np.int8]
    type Matrix = NDArray[np.uint8]

SCALE = 256
CUTS = [9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 40, 45, 51, 59, 67]
THRESHOLDS = [round(x * SCALE**2 / 100) for x in CUTS]


def labels(path: Path) -> list[str]:
    """Keep senses separate, in first appearance order."""
    with path.open(encoding="utf-8", newline="") as stream:
        return list(
            dict.fromkeys(
                label.removesuffix("[1]")
                for row in list(csv.reader(stream))[1:]
                for label in row[:3]
            )
        )


def context(folder: Path, rows: list[cases.Row]) -> NDArray[np.float64]:
    """Blend a word with its preferred neighbors to supply some sense context."""
    vectors: NDArray[np.float64] = np.load(folder / "vectors.npy", allow_pickle=False)
    neighbors: dict[int, set[int]] = defaultdict(set)
    for s, a, b, sign in rows:
        if sign:
            other = a if sign < 0 else b
            neighbors[s].add(other)
            neighbors[other].add(s)
    result = vectors.copy()
    for s, group in neighbors.items():
        result[s] += 0.5 * vectors[sorted(group)].mean(axis=0)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    result /= np.linalg.norm(result, axis=1, keepdims=True)
    return result


def quantize(folder: Path, rows: list[cases.Row]) -> Vectors:
    """Store one signed byte per coordinate."""
    result = context(folder, rows)
    return np.rint(result * SCALE).clip(-127, 127).astype(np.int8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.


def predict(vectors: Vectors, cuts: list[int]) -> Matrix:
    """Float32 matrix products are exact here, even for the largest int8 entries."""
    v = vectors.astype(np.float32)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    scores = v @ v.T
    ranks = np.full(scores.shape, 1, dtype=np.uint8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    for threshold in cuts:
        ranks += scores < threshold
    np.fill_diagonal(ranks, 0)
    return ranks


def preserve(rows: list[cases.Row], matrix: Matrix) -> dict[int, int]:
    """Merge ties and fit ranks inside feasible intervals along strict arrows."""
    classes = chains.Closure(rows)
    members: dict[int, set[chains.Pair]] = defaultdict(set)
    pred: dict[int, set[int]] = defaultdict(set)
    for s, a, b, sign in rows:
        indices = []
        for v in (a, b):
            pair = min(s, v), max(s, v)
            key = classes.class_id(pair)
            if key is None:
                raise ValueError(pair)
            members[key].add(pair)
            indices.append(key)
        i, j = indices
        if sign < 0:
            pred[j].add(i)
        if sign > 0:
            pred[i].add(j)
    order = list(TopologicalSorter({i: pred[i] for i in members}).static_order())
    hi = dict.fromkeys(order, 16)
    for i in reversed(order):
        for j in pred[i]:
            hi[j] = min(hi[j], hi[i] - 1)
    levels: dict[int, int] = {}
    changes = {}
    for i in order:
        desired = round(sum(int(matrix[p]) for p in members[i]) / len(members[i]))
        lo = 1 + max((levels[j] for j in pred[i]), default=0)
        if lo > hi[i]:
            raise ValueError("More than 16 ranks needed")
        levels[i] = min(hi[i], max(desired, lo))
        for a, b in members[i]:
            if matrix[(a, b)] != levels[i]:
                changes[a * len(matrix) + b] = levels[i]
                matrix[(a, b)] = matrix[(b, a)] = levels[i]
    validate(rows, matrix)
    return changes


def validate(rows: list[cases.Row], matrix: Matrix) -> None:
    """Reject any rank list contradicting an original decision."""
    for s, a, b, sign in rows:
        x, y = int(matrix[(s, a)]), int(matrix[(s, b)])
        if (x > y) - (x < y) != sign:
            raise ValueError((s, a, b, sign))


def save(folder: Path, vectors: Vectors, changes: dict[int, int]) -> None:
    """Write a self-contained binary model."""
    data = bytearray(reader.HEADER.pack(b"SV01", *vectors.shape, len(THRESHOLDS)))
    data.extend(struct.pack(f"<{len(THRESHOLDS)}i", *THRESHOLDS))
    data.extend(vectors.tobytes())
    for key, value in sorted(changes.items()):
        data.extend(reader.CHANGE.pack(key, value))
    encoded = lzma.compress(bytes(data))
    print(
        "Vector corrections",
        len(changes),
        "raw bytes",
        len(data),
        "XZ bytes",
        len(encoded),
    )
    (folder / "vectors.xz").write_bytes(encoded)


def verify(folder: Path, table: Matrix) -> None:
    """Rebuild the entire table from the saved vector model."""
    m = reader.Model(folder / "vectors.xz")
    v = np.array(m.vectors, dtype=np.int8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    result = predict(v, m.thresholds)
    for key, value in m.corrections.items():
        a, b = divmod(key, m.n)
        result[(a, b)] = result[(b, a)] = value
    if not np.array_equal(table, result):
        raise ValueError("Vector model did not reproduce the packed list")
    for a in range(len(table)):
        for b in (a, (a + 1) % m.n, (a * 137 + 91) % m.n):
            if m.rank(a, b) != table[(a, b)]:
                raise ValueError((a, b))


def build(path: Path, folder: Path) -> None:
    """Generate decisions, the table and both compression comparisons."""
    rows = cases.words(path)
    if (folder / "words.txt").read_text(encoding="utf-8").splitlines() != labels(path):
        raise ValueError("Unexpected word IDs")
    vectors = quantize(folder, rows)
    table = predict(vectors, THRESHOLDS)
    changes = preserve(rows, table)
    save(folder, vectors, changes)
    generate.save_table(table, 16, folder)
    generate.decide(table, folder)
    raw = (folder / "ranks.bin").read_bytes()
    decoded, cap = fit.load(raw)
    verify(folder, decoded)
    check.replay(path, folder, raw, decoded)
    # Move the rounding step to the end. Measure the expense of coding
    # this slightly different target using the same eight-bit generator.
    precise = context(folder, rows)
    scores = precise @ precise.T
    other = np.full(scores.shape, 1, dtype=np.uint8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    for cutoff in CUTS:
        other += scores < cutoff / 100
    np.fill_diagonal(other, 0)
    preserve(rows, other)
    baseline = predict(vectors, THRESHOLDS)
    print(
        "Full precision target, corrections to integer predictions",
        np.count_nonzero(baseline != other) // 2,
    )
    print("Changed ranks", np.count_nonzero(decoded != other) // 2)
    del scores, baseline, other
    print("Computing rank-one graph")
    guessed = fit.predict(decoded, cap)
    mismatch = decoded != guessed
    seen = {(min(s, x), max(s, x)) for s, a, b, _ in rows for x in (a, b)}
    wrong = int(np.count_nonzero(mismatch)) // 2
    known_wrong = sum(int(mismatch[p]) for p in seen)
    print(
        "Edges",
        np.count_nonzero(decoded == 1) // 2,
        "graph corrections",
        wrong,
        "unseen corrections",
        wrong - known_wrong,
    )
    # Allow an arbitrary mapping from each graph length to the most
    # frequent true rank for that length, including disconnected pairs.
    lengths = guessed.ravel().astype(np.int32)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    joint = np.bincount(lengths * 17 + decoded.ravel(), minlength=17 * 17).reshape(
        17, 17
    )
    print(
        "Corrections with remapped graph lengths",
        (decoded.size - int(np.sum(joint.max(axis=1)))) // 2,  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    )
    print("Table XZ bytes", len(lzma.compress(raw)))
    print("Graph XZ bytes", len(fit.encode(decoded, guessed, cap)))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
