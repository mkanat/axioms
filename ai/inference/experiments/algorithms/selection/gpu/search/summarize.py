"""Paired native CPU/GPU comparisons for the exact word-search experiment."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from math import comb
from pathlib import Path
from statistics import median


def interval(values: list[float], tests: int) -> str:
    """Simultaneous distribution-free intervals on paired median wall ratios."""
    n = len(values)
    if n != 48:
        raise ValueError("Expected all 48 blocks")
    side = sum(
        1
        for k in range(n // 2)
        if tests * 2 * sum(comb(n, j) for j in range(k + 1)) / 2**n <= 0.05
    )
    ordered = sorted(values)
    return f"{median(values):.3f} [{ordered[side - 1]:.3f}, {ordered[-side]:.3f}]"


def summarize(path: Path) -> None:
    """Print all three accounting boundaries with one family of intervals."""
    data: dict[str, list[dict[str, int]]] = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            suite = row.pop("suite")
            data[suite].append({k: int(v) for k, v in row.items()})
    if len(data) != 7:
        raise ValueError("Incomplete data")
    print("total comparisons", sum(r["count"] for rows in data.values() for r in rows))
    for name, rows in data.items():
        print(
            name,
            rows[0]["count"],
            "fallback",
            sum(r["fallback"] for r in rows) / (48 * rows[0]["count"]),
        )
        for level in ("encoded", "reuse", "fresh"):
            cpu = []
            gpu = []
            for row in rows:
                shared = 0 if level == "encoded" else row["encode_ns"]
                if level == "fresh":
                    shared += row["build_ns"]
                cpu.append((shared + row["native_ns"]) / 1e6)
                upload = row["upload_ns"] if level == "fresh" else 0
                gpu.append((shared + upload + row["gpu_ns"] + row["finish_ns"]) / 1e6)
            ratios = [x / y for x, y in zip(cpu, gpu, strict=True)]
            print(
                level,
                f"{median(cpu):.3f}",
                f"{median(gpu):.3f}",
                interval(ratios, 3 * len(data)),
            )


def scaling(path: Path) -> None:
    """Compare independent CPU and GPU wall times under equal encoding threads."""
    groups: dict[tuple[str, int], dict[int, dict[str, float]]] = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            runs = groups[(row["suite"], int(row["threads"]))]
            item = runs.setdefault(int(row["block"]), {})
            item[row["device"]] = (int(row["encode_ns"]) + int(row["run_ns"])) / 1e6
    if len(groups) != 12:
        raise ValueError("Incomplete scaling run")
    for key, blocks in sorted(groups.items()):
        pairs = list(blocks.values())
        print(
            *key,
            *(f"{median(r[d] for r in pairs):.3f}" for d in ("CPU", "GPU")),
            interval([r["GPU"] / r["CPU"] for r in pairs], len(groups)),
        )


if __name__ == "__main__":
    summarize(Path(sys.argv[1]))
    scaling(Path(sys.argv[2]))
