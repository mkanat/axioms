# /// script
# requires-python = ">=3.12"
# dependencies = ["wgpu==0.33.0", "numpy>=2"]
# ///
"""Time packed reachability tables on one CPU core and a hardware Vulkan GPU."""

# ruff: file-ignore[private-member-access, suspicious-non-cryptographic-random-usage]
from __future__ import annotations

import argparse
import csv
import ctypes
import gc
import struct
from collections import defaultdict
from importlib import import_module
from itertools import accumulate
from pathlib import Path
from random import Random
from time import perf_counter_ns as clock
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms import cases, chains
from ai.inference.experiments.algorithms.selection.gpu.search import samples

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row
    from numpy import ndarray

np = import_module("numpy")
wgpu = import_module("wgpu")
ROOT = Path(__file__).parent
LIMIT = 28_000
LARGE = 262_144
SMALL = 3000


def pair(x: int, y: int) -> tuple[int, int]:
    """Canonical unordered Entity pair."""
    return (x, y) if x < y else (y, x)


class Graph:
    """Layer the contracted graph once for both backends."""

    def __init__(self, rows: list[Row]) -> None:  # ruff: ignore[too-many-locals]
        """Assign consecutive IDs from sinks up, including isolated tied pairs."""
        ties = chains._contract_ties(rows)
        children: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
        parents: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
        for p, x, y, v in rows:
            a, b = pair(p, x), pair(p, y)
            u = ties.setdefault(a, a)
            w = ties.setdefault(b, b)
            if v:
                if v > 0:
                    u, w = w, u
                children[u].append(w)
                parents[w].append(u)
        pending = [k for k in dict.fromkeys(ties.values()) if k not in children]
        degrees = {k: len(row) for k, row in children.items()}
        ids = {}
        layers = []
        offsets = [0]
        edges = []
        while pending:
            layers.append(len(pending))
            next_layer = []
            for k in pending:
                ids[k] = len(ids)
                edges.extend(ids[c] for c in children.get(k, []))
                offsets.append(len(edges))
                for parent in parents.get(k, []):
                    degrees[parent] -= 1
                    if not degrees[parent]:
                        next_layer.append(parent)
            pending = next_layer
        if (
            len(ids) != len(set(ties.values()))
            or len(ids) > LIMIT
            or len(layers) > 128
            or len(edges) > 35000
        ):
            raise ValueError("Expected a consistent graph within the vertex limit")
        self.n = len(ids)
        self.stride = (self.n + 31) // 32
        self.offsets = np.array(offsets, dtype=np.uint32)
        self.edges = np.array(edges, dtype=np.uint32)
        self.layers = layers
        # These benchmarks have compact labels below 2**16.
        if any(not 0 <= a < b < 65536 for a, b in ties):
            raise ValueError("Expected distinct 16-bit nonnegative Entity IDs")
        keys = np.array([(a << 16) | b for a, b in ties], dtype=np.uint32)
        order = keys.argsort()
        self.keys = keys[order]
        self.labels = np.array([ids[v] for v in ties.values()], dtype=np.uint32)[order]

    def encode(self, q: ndarray) -> ndarray:
        """Convert triples involving observed pairs into a batch of two IDs."""
        if len(q) > LARGE or q.shape != (len(q), 3):
            raise ValueError("Batch outside benchmark limits")
        a, b = q[:, :1], q[:, 1:]
        keys = (np.minimum(a, b).astype(np.uint32) << 16) | np.maximum(a, b).astype(
            np.uint32
        )
        i = self.keys.searchsorted(keys)
        if not np.array_equal(self.keys[i], keys):
            raise ValueError("Queries must involve observed pairs")
        return cast("ndarray", self.labels[i])


class CPU:
    """Reusable scratch space for one-core C++."""

    def __init__(self, lib: Path) -> None:
        """Load a separately compiled library."""
        self.lib = ctypes.CDLL(str(lib.resolve()))
        for f in (self.lib.build, self.lib.lookup):
            f.argtypes = [ctypes.c_uint, ctypes.c_uint, *([ctypes.c_void_p] * 3)]
            f.restype = None
        self.bits = np.empty(LIMIT * ((LIMIT + 31) // 32), dtype=np.uint32)
        self.answers = np.empty(LARGE, dtype=np.uint32)

    def build(self, g: Graph) -> None:
        """Fill the index."""
        self.lib.build(
            g.n,
            g.stride,
            g.offsets.ctypes.data,
            g.edges.ctypes.data,
            self.bits.ctypes.data,
        )

    def lookup(self, g: Graph, q: ndarray) -> ndarray:
        """Write into reusable answer buffer."""
        self.lib.lookup(
            len(q),
            g.stride,
            self.bits.ctypes.data,
            q.ctypes.data,
            self.answers.ctypes.data,
        )
        return cast("ndarray", self.answers[: len(q)])


class GPU:
    """Reuse one pipeline and allocation, synchronizing at the timing boundaries."""

    def __init__(self) -> None:
        """Reject software adapters and require the integrated Radeon."""
        adapter = next(
            a
            for a in wgpu.gpu.enumerate_adapters_sync()
            if a.info["backend_type"] == "Vulkan"
            and a.info["adapter_type"] == "IntegratedGPU"
            and a.info["vendor_id"] == 0x1002
        )
        print(adapter.info, flush=True)
        self.device = device = adapter.request_device_sync()
        module = device.create_shader_module(code=(ROOT / "closure.wgsl").read_text())
        self.builder, self.reader = [
            device.create_compute_pipeline(
                layout="auto", compute={"module": module, "entry_point": entry}
            )
            for entry in ("build", "lookup")
        ]
        usage = wgpu.BufferUsage
        self.buffers = [
            device.create_buffer(size=size, usage=mode)
            for size, mode in [
                (256 * 129, usage.UNIFORM | usage.COPY_DST),
                ((LIMIT + 1) * 4, usage.STORAGE | usage.COPY_DST),
                (35000 * 4, usage.STORAGE | usage.COPY_DST),
                (LIMIT * ((LIMIT + 31) // 32) * 4, usage.STORAGE),
                (8 * LARGE, usage.STORAGE | usage.COPY_DST),
                (4 * LARGE, usage.STORAGE | usage.COPY_SRC),
            ]
        ]
        self.layers = [self.group(i, (1, 2, 3)) for i in range(128)]
        self.questions = self.group(128, (3, 4, 5))

    def group(self, i: int, slots: tuple[int, ...]) -> object:
        """Bind a layer's parameters to its aligned slot."""
        pipeline = self.reader if i == 128 else self.builder
        return self.device.create_bind_group(
            layout=pipeline.get_bind_group_layout(0),
            entries=[
                {
                    "binding": 0,
                    "resource": {
                        "buffer": self.buffers[0],
                        "offset": 256 * i,
                        "size": 12,
                    },
                },
                *[
                    {"binding": j, "resource": {"buffer": self.buffers[j]}}
                    for j in slots
                ],
            ],
        )

    def build(self, g: Graph) -> None:
        """Upload the graph, dispatch one layer at a time and wait for completion."""
        device = self.device
        layers = np.zeros((len(g.layers), 64), dtype=np.uint32)
        layers[:, 0] = list(accumulate(g.layers, initial=0))[:-1]
        layers[:, 1] = g.stride
        for i, data in enumerate((layers, g.offsets, g.edges)):
            device.queue.write_buffer(self.buffers[i], 0, data)
        cmd = device.create_command_encoder()
        compute = cmd.begin_compute_pass()
        compute.set_pipeline(self.builder)
        for level, count in enumerate(g.layers):
            compute.set_bind_group(0, self.layers[level])
            compute.dispatch_workgroups((g.stride + 63) // 64, count)
        compute.end()
        device.queue.submit([cmd.finish()])
        device.queue.on_submitted_work_done_sync()

    def lookup(self, g: Graph, q: ndarray) -> ndarray:
        """Upload query IDs and return all masks to the host."""
        device = self.device
        device.queue.write_buffer(
            self.buffers[0], 256 * 128, struct.pack("<III", 0, g.stride, len(q))
        )
        device.queue.write_buffer(self.buffers[4], 0, q)
        cmd = device.create_command_encoder()
        compute = cmd.begin_compute_pass()
        compute.set_pipeline(self.reader)
        compute.set_bind_group(0, self.questions)
        compute.dispatch_workgroups((len(q) + 63) // 64)
        compute.end()
        device.queue.submit([cmd.finish()])
        raw = device.queue.read_buffer(self.buffers[5], 0, 4 * len(q))
        return cast("ndarray", np.frombuffer(raw, dtype=np.uint32))


def trial(
    facts: list[Row],
    questions: list[ndarray],
    methods: dict[str, CPU | GPU],
    rng: Random,
) -> list[tuple[str | int, ...]]:
    """Time paired builds and two batches on each resident index, then verify all masks."""
    gc.collect()
    start = clock()
    g = Graph(facts)
    setup = clock() - start
    encoded = []
    for q in questions:
        start = clock()
        batch = g.encode(q)
        encoded.append((batch, clock() - start))
    out = []
    for k, method in enumerate(rng.sample(list(methods), 2)):
        machine = methods[method]
        start = clock()
        machine.build(g)
        build = clock() - start
        for order, (q, encoding) in enumerate(encoded):
            start = clock()
            result = machine.lookup(g, q)
            elapsed = clock() - start
            out.append(
                (
                    len(q),
                    g.n,
                    len(g.layers),
                    method,
                    k,
                    order,
                    setup,
                    encoding,
                    build,
                    elapsed,
                    result.copy(),
                )
            )
    ref = chains.Closure(facts)
    check = {
        frozenset({-1}): 1,
        frozenset({0}): 2,
        frozenset({1}): 4,
        frozenset({-1, 0, 1}): 7,
    }
    for i, q in enumerate(questions):
        expected = np.fromiter(
            (check[ref.answer(p, a, b)] for p, a, b in q.tolist()),
            dtype=np.uint32,
            count=len(q),
        )
        for j in (i, i + len(questions)):
            np.testing.assert_array_equal(out[j][-1], expected)
    return [
        (*row[:-1], *(int((row[-1] == mask).sum()) for mask in (1, 2, 4, 7)))
        for row in out
    ]


def main() -> None:
    """Run in random order with one discarded warmup for both graph families."""
    parser = argparse.ArgumentParser()
    parser.add_argument("library", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--words", type=Path, default=Path.home() / "projects/space-ai/space/words.csv"
    )
    parser.add_argument("--blocks", type=int, default=48)
    args = parser.parse_args()
    methods = {"CPU": CPU(args.library), "GPU": GPU()}
    rows = cases.words(args.words)
    pool = cases.implications(rows)
    universe = samples.universe(rows)
    dense = samples.universe(cast("list[Row]", cases.ordered(1, count=0).facts))
    rng = Random(224786)
    with args.output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "suite",
                "block",
                "seed",
                "queries",
                "vertices",
                "levels",
                "backend",
                "position",
                "batch_order",
                "prepare_ns",
                "encode_ns",
                "build_ns",
                "lookup_ns",
                "first",
                "tie",
                "second",
                "open",
            ]
        )
        for block in range(-1, args.blocks):
            seed = 792700 + block
            for suite in rng.sample(["words", "dense"], 2):
                if suite == "words":
                    facts = rows
                    questions = [
                        np.asarray(
                            cases.implied(seed, rows, pool).questions, dtype=np.int32
                        ),
                        samples.sample(seed, universe, LARGE),
                    ]
                else:
                    facts = cast("list[Row]", cases.ordered(seed, count=0).facts)
                    questions = [samples.sample(seed, dense, n) for n in (SMALL, LARGE)]
                rng.shuffle(questions)
                results = trial(facts, questions, methods, rng)
                if block >= 0:
                    writer.writerows((suite, block, seed, *r) for r in results)
                if block % 8 == 0:
                    print(
                        block,
                        suite,
                        [(r[3], r[0], r[8], r[9]) for r in results],
                        flush=True,
                    )
            f.flush()


if __name__ == "__main__":
    main()
