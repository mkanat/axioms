"""Compare saved formulas alone with every pair before the panel edits."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from numpy.typing import NDArray

    type Array = NDArray[np.int64]


def decode(data: bytes, n: int) -> tuple[Array, Array, int]:
    """Read a fitted function with 16 or 32 classes."""
    k = int.from_bytes(data[10:12], "little")
    periodic = data[12] & 64
    groups = data[12] & 63
    bits = (k - 1).bit_length()
    count = k if periodic else n
    # pyrefly: ignore[partially-unknown-type]
    labels = np.fromiter(
        (
            (
                int.from_bytes(
                    data[13 + (i * bits) // 8 : 15 + (i * bits) // 8], "little"
                )
                >> ((i * bits) % 8)
            )
            & (k - 1)
            for i in range(count)
        ),
        dtype=np.int64,
    )
    labels = np.resize(labels, n)
    rest = data[13 + (count * bits + 7) // 8 :]
    # pyrefly: ignore[partially-unknown-type]
    co = np.fromiter(
        ((x >> shift) & 15 for x in rest for shift in (0, 4)), dtype=np.int64
    )
    if groups not in {1, 6}:
        raise ValueError("unknown formula")
    return labels, co, groups


def check(path: Path, original: Array, *, addition: bool) -> None:
    """Decode the model without its exceptions and compare in bounded space."""
    n = len(original)
    labels, co, groups = decode(path.read_bytes(), n)
    for start in range(0, n, 128):
        a = original[start : start + 128, None]
        b = original[None, :]
        u = a * (a - 1) // 2
        v = b * (b - 1) // 2
        want = (
            a + b if addition else 3 * (u * b + v * a) + 5 * u * v + 7 * (a + b) + 9
        ) % 16
        x = labels[start : start + 128, None]
        y = labels[None, :]
        r = x * (x - 1) // 2
        s = y * (y - 1) // 2
        if groups == 1:
            got = co[(x + y) % 16]
        else:
            got = (
                co[0]
                + co[1] * (x + y)
                + co[2] * (r + s)
                + co[3] * x * y
                + co[4] * (r * y + s * x)
                + co[5] * r * s
            ) % 16
        if not np.array_equal(got, want):
            raise ValueError(f"mismatch in {path}")
    print(path.name, "matches the entire original function")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    # pyrefly: ignore[partially-unknown-type]
    ids = np.fromiter(range(6119), dtype=np.int64)
    rng = np.random.default_rng(847)
    permuted = rng.permutation(ids)
    # pyrefly: ignore[partially-unknown-type]
    labels = rng.integers(0, 16, size=len(ids), dtype=np.int64)
    check(folder / "addition-group.bin", labels, addition=True)
    check(folder / "addition-polynomial.bin", labels, addition=True)
    check(folder / "quartic-polynomial.bin", ids, addition=False)
    check(folder / "permuted-polynomial.bin", permuted, addition=False)
