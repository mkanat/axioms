"""Generate identical comparison workloads for native CPU and GPU benchmarks."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np


def main() -> None:
    """Write symmetric row-major little-endian int32 matrices with a sentinel diagonal."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--sizes", nargs="+", type=int, default=[256, 512, 1024, 2048])
    parser.add_argument("--seeds", nargs="+", type=int, default=[42, 43, 44])
    parser.add_argument(
        "--line",
        action="store_true",
        help="Also generate ordered and relabeled points on a line",
    )
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    for n in args.sizes:
        size = n * (n - 1) // 2
        if n < 2 or size > np.iinfo(np.int32).max:
            parser.error("Need at least two Entities with differences fitting in int32")
        i, j = np.triu_indices(n, 1)
        matrix = np.ndarray((n, n), dtype="<i4")
        for model in ("strict", "five"):
            for seed in args.seeds:
                rng = np.random.default_rng(seed)
                values = (
                    rng.permutation(size)
                    if model == "strict"
                    else rng.integers(5, size=size)  # pyrefly: ignore[partially-unknown-type]
                )
                np.fill_diagonal(matrix, np.iinfo(np.int32).max)
                matrix[(i, j)] = matrix[(j, i)] = values
                matrix.tofile(args.directory / f"{n}-{model}-{seed}.bin")
        if args.line:
            for seed in args.seeds:
                positions = np.ndarray(n, dtype="<i4")
                positions[:] = range(n)
                for name in ("line", "shuffled"):
                    matrix[:] = abs(positions[:, None] - positions[None, :])
                    np.fill_diagonal(matrix, np.iinfo(np.int32).max)
                    matrix.tofile(args.directory / f"{n}-{name}-{seed}.bin")
                    if name == "line":
                        np.random.default_rng(seed).shuffle(positions)


if __name__ == "__main__":
    main()
