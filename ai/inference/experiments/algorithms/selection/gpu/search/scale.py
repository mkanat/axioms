# /// script
# requires-python = ">=3.12"
# dependencies = ["wgpu==0.33.0", "numpy>=2", "vulkan==1.3.275.1"]
# ///
"""Fresh paired trials with native workers and the same Radeon search."""

from __future__ import annotations

import argparse
import csv
import gc
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as now
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.algorithms.cases import words
from ai.inference.experiments.algorithms.selection.gpu.search.measure import (
    GPU,
    cases,
    compile_cpu,
)

if TYPE_CHECKING:
    import ctypes as c


def timed(
    cpu: c.CDLL, index: int, queries: np.ndarray, threads: int, gpu: GPU | None
) -> tuple[np.ndarray, int, int, int]:
    """Include fresh parallel question encoding on each path."""
    n = len(queries)
    start = now()
    ids = np.ndarray((n, 2), dtype="u4")
    if threads == 1:
        cpu.encode(index, n, queries.ctypes.data, ids.ctypes.data)
    else:
        cpu.parallel_encode(index, n, queries.ctypes.data, ids.ctypes.data, threads)
    ready = now()
    fallback = 0
    if gpu is not None:
        result = gpu.run(ids)
        fallback = cpu.search(index, n, ids.ctypes.data, result.ctypes.data, 1)
    else:
        result = np.ndarray(n, dtype="u4")
        if threads == 1:
            cpu.search(index, n, ids.ctypes.data, result.ctypes.data, 0)
        else:
            cpu.parallel_search(index, n, ids.ctypes.data, result.ctypes.data, threads)
    return result, ready - start, now() - ready, fallback


def main() -> None:
    """Benchmark CPU and GPU runs under matching budgets for query encoding."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rng = Random(292700)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Paired trials.
    with (
        TemporaryDirectory() as folder,
        args.output.open("x", encoding="utf-8", newline="") as out,
    ):
        cpu = compile_cpu(folder, parallel=True)
        gpu = GPU()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "block",
                "suite",
                "count",
                "order",
                "threads",
                "device",
                "build_ns",
                "upload_ns",
                "encode_ns",
                "run_ns",
                "fallback",
            ]
        )
        for block, name, facts, queries, expected in cases(
            words(args.words), 48, first_seed=901300
        ):
            if name not in {"implied", "word65", "word262", "all"}:
                continue
            gc.collect()
            start = now()
            index = cpu.build(facts.ctypes.data, len(facts))
            built = now()
            if not index:
                raise ValueError("Cyclic input")
            try:
                gpu.upload(cpu, index, len(queries))
                uploaded = now()
                jobs = [
                    (threads, engine)
                    for threads in (1, 4, 16)
                    for engine in (None, gpu)
                ]
                rng.shuffle(jobs)
                results = []
                for order, (threads, engine) in enumerate(jobs):
                    answer, encode, elapsed, redos = timed(
                        cpu, index, queries, threads, engine
                    )
                    results.append(answer)
                    if block >= 0:
                        writer.writerow(
                            [
                                block,
                                name,
                                len(queries),
                                order,
                                threads,
                                "CPU" if engine is None else "GPU",
                                built - start,
                                uploaded - built,
                                encode,
                                elapsed,
                                redos,
                            ]
                        )
                for answer in results:
                    np.testing.assert_array_equal(answer, expected)
                out.flush()
            finally:
                cpu.destroy(index)
            if block % 12 == 11 and name == "all":
                print("block", block, flush=True)


if __name__ == "__main__":
    main()
