# /// script
# requires-python = ">=3.12"
# dependencies = ["wgpu==0.33.0", "numpy>=2", "vulkan==1.3.275.1"]
# ///
"""Compare row sorting kernels on a hardware Vulkan device via wgpu-native."""

from __future__ import annotations

import argparse
import struct
from importlib import import_module
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np

wgpu = import_module("wgpu")


def period(vendor: int, chip: int) -> float:
    """Convert wgpu-native's Vulkan timestamp ticks to nanoseconds."""
    vk = import_module("vulkan")
    instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo(), None)
    try:
        for physical in vk.vkEnumeratePhysicalDevices(instance):
            p = vk.vkGetPhysicalDeviceProperties(physical)
            if (p.vendorID, p.deviceID) == (
                vendor,
                chip,
            ):
                return float(p.limits.timestampPeriod)
    finally:
        vk.vkDestroyInstance(instance, None)
    raise RuntimeError("No matching Vulkan timestamp period")


class Hardware:
    """Require a real GPU, Vulkan timestamps and enough workgroup memory."""

    def __init__(self, n: int) -> None:
        """Select a real adapter."""
        adapter = next(
            (
                a
                for a in wgpu.gpu.enumerate_adapters_sync()
                if a.info["backend_type"] == "Vulkan"
                and a.info["adapter_type"] in {"IntegratedGPU", "DiscreteGPU"}
            ),
            None,
        )
        if adapter is None:
            raise RuntimeError("No hardware Vulkan GPU found")
        print(adapter.info, flush=True)
        self.tick: float = period(adapter.info["vendor_id"], adapter.info["device_id"])
        print("ns/tick", self.tick, flush=True)
        self.device = adapter.request_device_sync(
            required_features=["timestamp-query"],
            required_limits={
                "max-compute-workgroup-size-x": min(1024, n),
                "max-compute-invocations-per-workgroup": min(1024, n),
                "max-compute-workgroup-storage-size": 16 * n + 8,
            },
        )


class Bench:
    """Compile once per size and method and reuse device buffers."""

    def __init__(self, hardware: Hardware, n: int, method: str) -> None:
        """Allocate inputs, output, pipeline and timestamp queries."""
        self.device = device = hardware.device
        self.n: int = n
        self.method: str = method
        source = (
            Path(__file__)
            .with_suffix(".wgsl")
            .read_text()
            .replace("ROW_SIZE", str(n))
            .replace("HALF_SIZE", str(n // 2))
            .replace("LANES", str(min(n, 1024)))
        )
        if method == "unrolled":
            stages = [
                f"exchange(lane,{1 << width}u,{1 << stride}u);"
                for width in range(1, n.bit_length())
                for stride in reversed(range(width))
            ]
            source = (
                source[: source.index("    for (var width")]
                + "\n".join(stages)
                + source[source.index("    // A new tie") :]
            )
            method = "bitonic"
        if method == "stats":
            source = source.replace(
                "// STATS", "ranks[base+i] = i32((steps[k]<<16u) | asked[k]);"
            )
        module = device.create_shader_module(code=source)
        self.pipeline = device.create_compute_pipeline(
            layout="auto",
            compute={
                "module": module,
                "entry_point": "pivot" if method == "stats" else method,
            },
        )
        usage = wgpu.BufferUsage
        self.input = device.create_buffer(
            size=n * n * 4, usage=usage.STORAGE | usage.COPY_DST
        )
        self.output = device.create_buffer(
            size=n * n * 4, usage=usage.STORAGE | usage.COPY_SRC
        )
        self.query = device.create_query_set(type="timestamp", count=2)
        self.times = device.create_buffer(
            size=16, usage=usage.QUERY_RESOLVE | usage.COPY_SRC
        )
        self.group = device.create_bind_group(
            layout=self.pipeline.get_bind_group_layout(0),
            entries=[
                {"binding": i, "resource": {"buffer": buf}}
                for i, buf in enumerate((self.input, self.output))
            ],
        )

    def run(self, matrix: np.ndarray) -> tuple[float, float, np.ndarray]:
        """Measure GPU pass in millions of ticks and input through host result in ms."""
        start = perf_counter_ns()
        self.device.queue.write_buffer(self.input, 0, matrix)
        cmd = self.device.create_command_encoder()
        compute = cmd.begin_compute_pass(
            timestamp_writes={
                "query_set": self.query,
                "beginning_of_pass_write_index": 0,
                "end_of_pass_write_index": 1,
            }
        )
        compute.set_pipeline(self.pipeline)
        compute.set_bind_group(0, self.group)
        if self.method == "count":
            compute.dispatch_workgroups(self.n // 128, self.n)
        else:
            compute.dispatch_workgroups(self.n)
        compute.end()
        cmd.resolve_query_set(self.query, 0, 2, self.times, 0)
        self.device.queue.submit([cmd.finish()])
        result = self.device.queue.read_buffer(self.output)
        elapsed = perf_counter_ns() - start
        begin, end = struct.unpack("<QQ", self.device.queue.read_buffer(self.times))
        return (
            (end - begin) / 1e6,
            elapsed / 1e6,
            np.ndarray(matrix.shape, dtype="<i4", buffer=result),
        )


def benchmark(hardware: Hardware, args: argparse.Namespace, n: int, model: str) -> None:
    """Check all ranks exactly before pooling samples."""
    methods = {
        method: Bench(hardware, n, method) for method in (*args.methods, "stats")
    }
    samples: dict[str, list[tuple[float, float]]] = {
        method: [] for method in args.methods
    }
    stats: list[tuple[int, int]] = []
    for seed in args.seeds:
        path = args.directory / f"{n}-{model}-{seed}.bin"
        matrix = np.ndarray((n, n), dtype="<i4", buffer=path.read_bytes())
        truth = matrix.copy()
        for i, row in enumerate(matrix):
            truth[i] = np.sort(row).searchsorted(row)
        np.fill_diagonal(truth, -1)
        _, _, packed = methods["stats"].run(matrix)
        stats.append(
            (
                sum(memoryview(packed).cast("B").cast("H")[::2]),
                int((packed >> 16).max()),
            )
        )
        for t in range(args.runs + 1):
            order = args.methods
            offset = t % len(order)
            for method in order[offset:] + order[:offset]:
                gpu, elapsed, output = methods[method].run(matrix)
                if not np.array_equal(output, truth):
                    raise ValueError(f"Rank error on {method} {n} {model} {seed}")
                if t:
                    samples[method].append((gpu, elapsed))
    report(n, model, samples, stats, hardware.tick)


def report(
    n: int,
    model: str,
    samples: dict[str, list[tuple[float, float]]],
    stats: list[tuple[int, int]],
    tick: float,
) -> None:
    """Show pooled pass and wall medians in milliseconds."""
    depth = n.bit_length() - 1
    layers = depth * (depth + 1) // 2
    for method, times in samples.items():
        if method == "count":
            q, r = n * (n - 1) * (n - 2), 1
        elif method in {"bitonic", "unrolled"}:
            q, r = n * ((n // 2 - 1) * layers + n - 2), layers + 1
        else:
            q, r = map(median, zip(*stats, strict=True))
        gpu, elapsed = map(median, zip(*times, strict=True))
        print(
            n, model, method, q, r, round(gpu * tick, 4), round(elapsed, 4), flush=True
        )


def main() -> None:
    """Read standard hardware inputs and measure each kernel."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--sizes", nargs="+", type=int, default=[256, 512, 1024, 2048])
    parser.add_argument("--seeds", nargs="+", type=int, default=[42, 43, 44])
    parser.add_argument(
        "--methods",
        nargs="+",
        choices=["bitonic", "unrolled", "pivot", "count"],
        default=["bitonic", "unrolled", "pivot", "count"],
    )
    parser.add_argument(
        "--models",
        nargs="+",
        choices=["strict", "five", "line", "shuffled"],
        default=["strict", "five"],
    )
    parser.add_argument("--runs", type=int, default=4)
    args = parser.parse_args()
    if any(n not in {256, 512, 1024, 2048} for n in args.sizes) or args.runs < 1:
        parser.error("Sizes must be powers of two from 256 to 2048, runs positive")
    hardware = Hardware(max(args.sizes))
    print("Entities model method comparisons rounds pass_ms wall_ms")
    for n in args.sizes:
        for model in args.models:
            benchmark(hardware, args, n, model)


if __name__ == "__main__":
    main()
