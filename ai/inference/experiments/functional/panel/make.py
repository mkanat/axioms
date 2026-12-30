"""Create seven compatible completions, checking every original answer."""

from __future__ import annotations

import csv
import math
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.compiler.functions import generate, model

if TYPE_CHECKING:
    from numpy.typing import NDArray

    type Matrix = NDArray[np.int64]


def polynomial(x: Matrix) -> Matrix:
    """Symmetric, integer-valued polynomial, reduced to four bits."""
    a = x[:, None]
    b = x[None, :]
    u = a * (a - 1) // 2
    v = b * (b - 1) // 2
    return (3 * (u * b + v * a) + 5 * u * v + 7 * (a + b) + 9) % 16


def check_counts(known: dict[tuple[int, int], int]) -> int:
    """Check the completion count and bound for disconnected ranks."""
    degrees = Counter(a for p in known for a in p)
    n = len(degrees)
    if (n, len(known), max(degrees.values())) != (6119, 30206, 151):
        raise ValueError("Unexpected universe")
    m = n * (n - 1) // 2 - len(known)
    if m != 18687815:
        raise ValueError("Unexpected pair count")
    # Union bound over cuts at each rank. Treat k=1,2 exactly, then
    # bound the remaining sum by a geometric series.
    ratio = n * (15 / 16) ** (math.ceil(n / 2) - max(degrees.values()))
    if (
        16
        * (
            n * (15 / 16) ** 5967
            + math.comb(n, 2) * (15 / 16) ** (5966 * 2)
            + ratio**3 / (1 - ratio)
        )
        >= 2**-539
    ):
        raise ArithmeticError("Invalid union bound")
    return n


def main(path: Path, folder: Path) -> None:
    """Generate all inputs and write the checksums to standard output."""
    rows = cases.words(path)
    known = generate.levels(rows)
    n = check_counts(known)
    folder.mkdir(parents=True, exist_ok=True)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["input", "overrides", "original_decisions", "sha256"])

    def save(name: str, matrix: Matrix) -> None:
        changes = 0
        for (a, b), rank in known.items():
            changes += int(matrix[(a, b)] != rank - 1)
            matrix[(a, b)] = matrix[(b, a)] = rank - 1
        values = np.concatenate([row[i + 1 :] for i, row in enumerate(matrix)]).astype(  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
            np.uint8
        )
        if len(values) % 2 == 0 or values.max() >= 16:
            raise ValueError("Invalid unsigned ranks")
        packed = values[::2].copy()
        packed[:-1] |= values[1::2] << 4
        file = folder / (name + ".bin")
        file.write_bytes(model.HEADER.pack(b"SR01", n, 16, 4) + packed.tobytes())
        data = file.read_bytes()

        def read(a: int, b: int) -> int:
            if b < a:
                a, b = b, a
            i = a * (2 * n - a - 1) // 2 + b - a - 1
            return (data[10 + i // 2] >> (4 * (i % 2))) & 15

        for a, b, c, sign in rows:
            diff = read(a, b) - read(a, c)
            if (diff > 0) - (diff < 0) != sign:
                raise ValueError("Changed decision")
        writer.writerow([name, changes, len(rows), sha256(data).hexdigest()])

    ids = np.arange(n, dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    rng = np.random.default_rng(847)
    permuted = rng.permutation(ids)
    save("flat", np.full((n, n), 9, dtype=np.int64))  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    save("quartic", polynomial(ids))
    save("permuted", polynomial(permuted))
    labels = rng.integers(0, 16, size=n, dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    save("addition", (labels[:, None] + labels[None, :]) % 16)
    save(
        "hierarchy",
        np.array([x.bit_length() for x in range(8192)], dtype=np.int64)[  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
            permuted[:, None] ^ permuted[None, :]
        ],
    )
    # Mix two rules in the same universe. Crossing pairs use a third rule.
    blocks = polynomial(ids)
    half = n // 2
    blocks[half:, half:] = np.abs(ids[half:, None] - ids[None, half:]) % 16
    blocks[:half, half:] = 15
    blocks[half:, :half] = 15
    save("mixed", blocks)
    del blocks
    save("uniform", rng.integers(0, 16, size=(n, n), dtype=np.int64))  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
