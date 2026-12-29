# /// script
# requires-python = ">=3.12"
# dependencies = ["wgpu==0.33.0", "numpy>=2", "vulkan==1.3.275.1"]
# ///
"""Run paired native and GPU searches on the same compressed order graph."""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded paired trials.
from __future__ import annotations

import argparse
import csv
import ctypes as c
import gc
import subprocess
from importlib import import_module
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as now
from typing import TYPE_CHECKING, cast

import numpy as np
from ai.inference.experiments.algorithms.cases import (
    holdout,
    implications,
    implied,
    ordered,
    words,
)
from ai.inference.experiments.algorithms.chains import Closure, Search
from ai.inference.experiments.algorithms.selection.gpu.search.samples import (
    sample,
    universe,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.experiments.algorithms.cases import Row

wgpu = import_module("wgpu")
FILES = Path(__file__).parent
WORD_COUNTS = {"word65": 65536, "word262": 262144, "all": 756915}


def packed(data: object) -> np.ndarray:
    """Build a contiguous array of native 32-bit words for the C++ ABI."""
    return np.asarray(data, dtype=np.int32, order="C")  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.


def compile_cpu(folder: str, *, parallel: bool = False) -> c.CDLL:
    """Build the CPU baseline and graph encoder."""
    lib = Path(folder) / "search.so"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-march=native",
            "-O3",
            "-fPIC",
            "-shared",
            *(["-fopenmp"] if parallel else []),
            str(FILES / "index.cpp"),
            "-o",
            str(lib),
        ],
        check=True,
    )
    cpu = c.CDLL(str(lib))
    ptr, u32 = c.c_void_p, c.c_uint32
    cpu.build.argtypes, cpu.build.restype = [ptr, u32], ptr
    cpu.view.argtypes, cpu.view.restype = [ptr, u32, ptr], u32
    cpu.destroy.argtypes, cpu.destroy.restype = [ptr], None
    cpu.encode.argtypes, cpu.encode.restype = [ptr, u32, ptr, ptr], None
    cpu.search.argtypes, cpu.search.restype = [ptr, u32, ptr, ptr, c.c_bool], u32
    if parallel:
        for routine in (cpu.parallel_encode, cpu.parallel_search):
            routine.argtypes, routine.restype = [ptr, u32, ptr, ptr, c.c_int], None
    return cpu


class GPU:
    """One hardware device and pipeline shared across batches."""

    def __init__(self) -> None:
        """Compile an exact bounded traversal, rejecting software adapters."""
        adapter = next(
            a
            for a in wgpu.gpu.enumerate_adapters_sync()
            if a.info["backend_type"] == "Vulkan"
            and a.info["adapter_type"] in {"IntegratedGPU", "DiscreteGPU"}
        )
        print(adapter.info, flush=True)
        self.device = adapter.request_device_sync()
        self.pipeline = self.device.create_compute_pipeline(
            layout="auto",
            compute={
                "module": self.device.create_shader_module(
                    code=(FILES / "search.wgsl").read_text()
                ),
                "entry_point": "main",
            },
        )
        self.queue = self.device.queue
        self.input = self.output = self.group = None

    def upload(self, cpu: c.CDLL, index: int, count: int) -> None:
        """Build device buffers, including graph transfer and synchronization."""
        buf = []
        for i in range(3):
            ptr = c.POINTER(c.c_uint32)()
            length = cpu.view(index, i, c.byref(ptr))
            data = np.ctypeslib.as_array(ptr, (length,)) if length else packed([0])
            buf.append(
                self.device.create_buffer_with_data(
                    data=data, usage=wgpu.BufferUsage.STORAGE
                )
            )
        self.input = self.device.create_buffer(
            size=count * 8, usage=wgpu.BufferUsage.STORAGE | wgpu.BufferUsage.COPY_DST
        )
        self.output = self.device.create_buffer(
            size=count * 4, usage=wgpu.BufferUsage.STORAGE | wgpu.BufferUsage.COPY_SRC
        )
        self.group = self.device.create_bind_group(
            layout=self.pipeline.get_bind_group_layout(0),
            entries=[
                {"binding": i, "resource": {"buffer": v}}
                for i, v in enumerate([*buf, self.input, self.output])
            ],
        )
        self.queue.on_submitted_work_done_sync()

    def run(self, ids: np.ndarray) -> np.ndarray:
        """Upload queries and return a fully materialized host mask per query."""
        self.queue.write_buffer(self.input, 0, ids)
        cmd = self.device.create_command_encoder()
        compute = cmd.begin_compute_pass()
        compute.set_pipeline(self.pipeline)
        compute.set_bind_group(0, self.group)
        compute.dispatch_workgroups((len(ids) + 63) // 64)
        compute.end()
        self.queue.submit([cmd.finish()])
        return np.ndarray(
            len(ids), dtype="u4", buffer=self.queue.read_buffer(self.output)
        ).copy()


def masks(index: Search | Closure, queries: np.ndarray) -> np.ndarray:
    """Use the repository's existing independent Python implementations."""
    return packed(
        [
            sum(1 << (v + 1) for v in index.answer(p, a, b))
            for p, a, b in queries.tolist()
        ],
    )


def cases(
    rows: list[Row], blocks: int, *, first_seed: int = 792700
) -> Iterator[tuple[int, str, np.ndarray, np.ndarray, np.ndarray]]:
    """Warm up on a separate seed before 48 randomized paired blocks."""
    pool = implications(rows)
    menu = universe(rows)
    # Validate every distinct word question once, then gather by row number.
    truth = masks(Closure(rows), menu)
    menu = np.column_stack((menu, packed(range(len(menu)))))
    dense_menu = universe(cast("list[Row]", ordered(0, count=0).facts))
    for block in range(-1, blocks):
        seed = first_seed + block
        dense = cast("list[Row]", ordered(seed, count=0).facts)
        methods = ["held", "implied", *WORD_COUNTS, "dense3", "dense262"]
        Random(seed).shuffle(methods)
        for name in methods:
            facts = rows
            if name == "held":
                held = holdout(seed, rows)
                facts = cast("list[Row]", held.facts)
                queries = packed(held.questions)
                expected = masks(Search(facts), queries)
            elif name == "implied":
                known = implied(seed, rows, pool)
                queries = packed(known.questions)
                expected = packed(
                    [1 << (next(iter(ans)) + 1) for ans in known.reference]
                )
            elif name in WORD_COUNTS:
                batch = sample(seed, menu, WORD_COUNTS[name])
                queries = batch[:, :3].copy()
                expected = truth[batch[:, 3]]
                flipped = batch[:, 1] > batch[:, 2]
                expected[flipped] = packed([0, 4, 2, 0, 1, 0, 0, 7])[expected[flipped]]
            else:
                facts = dense
                queries = sample(seed, dense_menu, 3000 if name == "dense3" else 262144)
                # Every comparison is fixed. Reconstruct tied ranks directly
                # from each sorted subject list by contracting equalities.
                expected = dense_answers(facts, queries)
            yield block, name, packed(facts), queries, expected


def dense_answers(rows: list[Row], queries: np.ndarray) -> np.ndarray:
    """Recover all forced individual comparisons from adjacent ranks."""
    rank = np.ndarray((96, 96), dtype="i4")
    rank.fill(0)
    links = {(p, a): (b, v) for p, a, b, v in rows}
    heads = {(p, a) for p, a, _, _ in rows} - {(p, b) for p, _, b, _ in rows}
    for p, start in heads:
        a = start
        while (p, a) in links:
            b, v = links[(p, a)]
            rank[(p, b)] = rank[(p, a)] - v
            a = b
    p, a, b = queries.T
    return packed(1 << (1 + np.sign(rank[(p, a)] - rank[(p, b)])))


def compare(  # ruff: ignore[too-many-arguments]  # Both engines, one paired workload.
    cpu: c.CDLL,
    gpu: GPU,
    facts: np.ndarray,
    queries: np.ndarray,
    expected: np.ndarray,
    *,
    gpu_first: bool,
) -> list[int]:
    """Charge shared index creation and pair lookup to both methods."""
    count = len(queries)
    gc.collect()
    start = now()
    index = cpu.build(facts.ctypes.data, len(facts))
    built = now()
    if not index:
        raise ValueError("Cyclic strict comparison")
    try:
        ids = np.ndarray((count, 2), dtype="u4")
        cpu.encode(index, count, queries.ctypes.data, ids.ctypes.data)
        encoded = now()

        def native_run() -> tuple[np.ndarray, int]:
            before = now()
            answers = np.ndarray(count, dtype="u4")
            cpu.search(index, count, ids.ctypes.data, answers.ctypes.data, 0)
            return answers, now() - before

        first = None if gpu_first else native_run()
        then = now()
        gpu.upload(cpu, index, count)
        ready = now()
        result = gpu.run(ids)
        transferred = now()
        fallback = cpu.search(index, count, ids.ctypes.data, result.ctypes.data, 1)
        done = now()
        baseline, native = first if first is not None else native_run()
        np.testing.assert_array_equal(expected, baseline)
        np.testing.assert_array_equal(expected, result)
        return [
            built - start,
            encoded - built,
            native,
            ready - then,
            transferred - ready,
            done - transferred,
            fallback,
        ]
    finally:
        cpu.destroy(index)


def main() -> None:
    """Write one paired timing row per graph and query batch."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--blocks", type=int, default=48)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        cpu = compile_cpu(folder)
        start = now()
        gpu = GPU()
        print("device + pipeline ns", now() - start, flush=True)
        rng = Random(2098336)
        with args.output.open("x", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(
                [
                    "block",
                    "suite",
                    "count",
                    "gpu_first",
                    "build_ns",
                    "encode_ns",
                    "native_ns",
                    "upload_ns",
                    "gpu_ns",
                    "finish_ns",
                    "fallback",
                ]
            )
            for block, name, facts, queries, expected in cases(
                words(args.words), args.blocks
            ):
                first = bool(rng.randrange(2))
                result = compare(cpu, gpu, facts, queries, expected, gpu_first=first)
                if block >= 0:
                    writer.writerow([block, name, len(queries), int(first), *result])
                    out.flush()
                if block <= 0 or block % 12 == 11:
                    print(block, name, *result, flush=True)


if __name__ == "__main__":
    main()
