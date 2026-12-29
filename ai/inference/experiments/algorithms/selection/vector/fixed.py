# /// script
# requires-python = ">=3.12"
# dependencies = ["wgpu==0.33.0", "numpy>=2", "vulkan==1.3.275.1"]
# ///
"""Measure packed matrices, sparse rows and ordinary search on a fixed team."""

from __future__ import annotations

import csv
import ctypes as c
import sys
from pathlib import Path
from random import Random
from time import perf_counter_ns as now

import numpy as np
from ai.inference.experiments.algorithms.cases import words
from ai.inference.experiments.algorithms.selection.gpu.search.measure import cases
from ai.inference.experiments.algorithms.selection.vector.measure import load


def compare(lib: c.CDLL, data: Path, output: Path) -> None:  # ruff: ignore[too-many-branches,too-many-statements]  # Preserve the measured loop.
    """Shuffle both construction and lookup among methods in each block."""
    rng = Random(623510)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Timing order.
    ptr, u, i = c.c_void_p, c.c_uint32, c.c_int
    lib.assemble.argtypes, lib.assemble.restype = [ptr, i], ptr
    lib.lookup.argtypes, lib.lookup.restype = [ptr, u, ptr, ptr, i], None
    lib.dispose.argtypes, lib.dispose.restype = [ptr], None
    with output.open("x", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "block",
                "suite",
                "count",
                "order",
                "method",
                "graph_ns",
                "index_ns",
                "run_ns",
            ]
        )
        for block, name, facts, queries, expected in cases(
            words(data), 48, first_seed=9270301
        ):
            n = len(queries)
            start = now()
            graph = lib.build(facts.ctypes.data, len(facts))
            shared = now() - start
            if not graph:
                raise ValueError("Cyclic graph")
            jobs = ["Search", "AVX512", "Matrix"]
            rng.shuffle(jobs)
            try:
                for order, method in enumerate(jobs):
                    start = now()
                    if method == "AVX512":
                        index = lib.prepare(graph)
                    elif method == "Matrix":
                        index = lib.assemble(graph, 16)
                    else:
                        index = graph
                    begin = now()
                    if not index:
                        raise ValueError("ID overflow")
                    result = np.ndarray(n, dtype="u4")
                    if method == "Search":
                        ids = np.ndarray((n, 2), dtype="u4")
                        lib.parallel_encode(
                            graph, n, queries.ctypes.data, ids.ctypes.data, 16
                        )
                        lib.parallel_search(
                            graph, n, ids.ctypes.data, result.ctypes.data, 16
                        )
                        del ids
                    elif method == "AVX512":
                        lib.scan(
                            index, n, queries.ctypes.data, result.ctypes.data, 16, 2
                        )
                    else:
                        lib.lookup(
                            index, n, queries.ctypes.data, result.ctypes.data, 16
                        )
                    elapsed = now() - begin
                    if method == "AVX512":
                        lib.release(index)
                    elif method == "Matrix":
                        lib.dispose(index)
                    if not np.array_equal(result, expected):
                        raise ValueError((name, block, method))
                    if block >= 0:
                        writer.writerow(
                            [
                                block,
                                name,
                                n,
                                order,
                                method,
                                shared,
                                begin - start,
                                elapsed,
                            ]
                        )
                    del result
            finally:
                lib.destroy(graph)
            out.flush()


if __name__ == "__main__":
    compare(load(Path(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3]))
