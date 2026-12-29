# /// script
# requires-python = ">=3.12"
# dependencies = ["wgpu==0.33.0", "numpy>=2", "vulkan==1.3.275.1"]
# ///
"""Compare automatic, disabled and explicit vectorization on identical rows."""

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

METHODS = ("Scalar", "Auto", "AVX512", "Search")


def load(path: Path) -> c.CDLL:
    """Attach the native graph and row routines."""
    lib = c.CDLL(str(path.resolve()))
    ptr, u, i = c.c_void_p, c.c_uint32, c.c_int
    lib.build.argtypes, lib.build.restype = [ptr, u], ptr
    lib.prepare.argtypes, lib.prepare.restype = [ptr], ptr
    for delete in (lib.destroy, lib.release):
        delete.argtypes, delete.restype = [ptr], None
    for fn in (lib.parallel_encode, lib.parallel_search):
        fn.argtypes, fn.restype = [ptr, u, ptr, ptr, i], None
    lib.scan.argtypes, lib.scan.restype = [ptr, u, ptr, ptr, i, i], None
    return lib


def measure(lib: c.CDLL, data: Path, output: Path) -> None:
    """Use one graph per block and charge additional preparation to row methods."""
    rng = Random(9861351)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Timing order.
    with output.open("x", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "block",
                "suite",
                "count",
                "order",
                "threads",
                "method",
                "graph_ns",
                "rows_ns",
                "run_ns",
            ]
        )
        for block, name, facts, queries, expected in cases(
            words(data), 48, first_seed=881001
        ):
            n = len(queries)
            start = now()
            graph = lib.build(facts.ctypes.data, len(facts))
            built = now()
            if not graph:
                raise ValueError("Cyclic graph")
            rows = lib.prepare(graph)
            ready = now()
            try:
                if not rows:
                    raise ValueError("Record exceeds 16-bit ID range")
                jobs = [(t, m) for t in (1, 4, 16) for m in METHODS]
                rng.shuffle(jobs)
                for order, (threads, method) in enumerate(jobs):
                    begin = now()
                    result = np.empty(n, dtype="u4")  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
                    if method == "Search":
                        ids = np.empty((n, 2), dtype="u4")  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
                        lib.parallel_encode(
                            graph, n, queries.ctypes.data, ids.ctypes.data, threads
                        )
                        lib.parallel_search(
                            graph, n, ids.ctypes.data, result.ctypes.data, threads
                        )
                        del ids
                    else:
                        lib.scan(
                            rows,
                            n,
                            queries.ctypes.data,
                            result.ctypes.data,
                            threads,
                            METHODS.index(method),
                        )
                    elapsed = now() - begin
                    if not np.array_equal(result, expected):
                        raise ValueError((block, name, method, threads))
                    if block >= 0:
                        writer.writerow(
                            [
                                block,
                                name,
                                n,
                                order,
                                threads,
                                method,
                                built - start,
                                ready - built,
                                elapsed,
                            ]
                        )
                    del result
            finally:
                lib.release(rows)
                lib.destroy(graph)
            out.flush()


if __name__ == "__main__":
    measure(load(Path(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3]))
