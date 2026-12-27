"""Rank numerical feature vectors of 128 signs, and check comparison-only inference."""

from __future__ import annotations

import argparse
import ctypes
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import TYPE_CHECKING

import torch

from batched_rank import FEATURES, direct_ranks, infer
from similarity import check_entity_count

if TYPE_CHECKING:
    from collections.abc import Callable

    from torch import Tensor


def histogram(gram: Tensor) -> Tensor:
    """Count strictly closer alternatives for each element of each row."""
    n = gram.size(0)
    bins = (FEATURES - gram.long()) // 2
    bins.fill_diagonal_(FEATURES + 1)
    counts = torch.zeros((n, FEATURES + 2), dtype=torch.int)
    counts.scatter_add_(1, bins, torch.ones_like(bins, dtype=torch.int))
    before = counts.cumsum(dim=1, dtype=torch.int) - counts
    return before.gather(1, bins).fill_diagonal_(-1)


def packed_kernel(path: Path, threads: int) -> Callable[[Tensor], Tensor]:
    """Wrap rank_signs from the local benchmark library."""
    rank = ctypes.CDLL(str(path.resolve())).rank_signs
    rank.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
    rank.restype = None

    def packed(x: Tensor) -> Tensor:
        if (
            x.dtype != torch.float32
            or x.device.type != "cpu"
            or not x.is_contiguous()
            or x.ndim != 2
            or x.size(1) != 128
        ):
            raise ValueError("Expected a contiguous n by 128 float32 CPU tensor")
        n = x.size(0)
        result = torch.empty((n, n), dtype=torch.int)
        rank(n, threads, x.data_ptr(), result.data_ptr())
        return result

    return packed


def benchmark(n: int, samples: int, packed: Callable[[Tensor], Tensor] | None) -> None:
    """Time from FP32 input to final ranks and isolate the products."""
    check_entity_count(n)
    measurements: dict[str, list[float]] = {}
    counts: list[int] = []
    rounds: list[int] = []

    def run(name: str, task: Callable[[], Tensor], expected: Tensor) -> None:
        start = perf_counter()
        actual = task()
        elapsed = perf_counter() - start
        if not torch.equal(actual, expected):
            raise ValueError(f"Mismatch in {name}")
        measurements.setdefault(name, []).append(1000 * elapsed)

    for sample in range(samples + 1):
        rng = torch.Generator().manual_seed(41 + sample)
        x = (2 * torch.randint(2, (n, FEATURES), generator=rng) - 1).float()
        y = x.bfloat16()
        # All intermediate FP32 sums are exact integers in [-128,128].
        gram = x @ x.T
        distances = (-gram).fill_diagonal_(torch.inf)
        reference = direct_ranks(distances)

        def bf16_hist(x: Tensor = x) -> Tensor:
            signs = x.bfloat16()
            return histogram(signs @ signs.T)

        def ask(a: Tensor, b: Tensor, c: Tensor, d: Tensor = distances) -> Tensor:
            return (d[(a, b)] - d[(a, c)]).sign().long()

        def compare(
            seed: int = 42 + sample,
            oracle: Callable[[Tensor, Tensor, Tensor], Tensor] = ask,
        ) -> Tensor:
            result, q, r = infer(n, oracle, "cpu", seed)
            counts.append(q)
            rounds.append(r)
            return result

        cases: list[tuple[str, Callable[[], Tensor], Tensor]] = [
            ("FP32 product", lambda x=x: x @ x.T, gram),
            ("BF16 product", lambda y=y: y @ y.T, gram),
            (
                "FP32 sort",
                lambda x=x: direct_ranks((-(x @ x.T)).fill_diagonal_(torch.inf)),
                reference,
            ),
            ("FP32 histogram", lambda x=x: histogram(x @ x.T), reference),
            ("BF16 histogram", bf16_hist, reference),
            ("quicksort after scores", compare, reference),
        ]
        if packed is not None:
            cases.append(("packed histogram", lambda x=x: packed(x), reference))
        offset = sample % len(cases)
        for name, task, expected in cases[offset:] + cases[:offset]:
            run(name, task, expected)
    for name, times in measurements.items():
        print(n, name, f"{median(times[1:]):.4f} ms")
    print(
        n,
        "quicksort medians",
        median(counts[1:]),
        "questions",
        median(rounds[1:]),
        "rounds",
        flush=True,
    )


def main() -> None:
    """Print medians over repeated trials, discarding the first run at each size."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, nargs="+")
    parser.add_argument("--samples", type=int, default=7)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--packed", type=Path)
    args = parser.parse_args()
    if args.samples < 1 or args.threads < 1:
        parser.error("samples and threads must be positive")
    torch.set_num_threads(args.threads)
    kernel = packed_kernel(args.packed, args.threads) if args.packed else None
    for n in args.n:
        benchmark(n, args.samples, kernel)


if __name__ == "__main__":
    main()
