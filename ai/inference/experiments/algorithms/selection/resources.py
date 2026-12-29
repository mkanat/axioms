"""Check and summarize the word timing, contention and allocation records."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval
from ai.inference.experiments.algorithms.selection.memory import METHODS, ROOT

SUITES = ("reuse_one", "reuse_three", "reuse_six", "words_implied")
REPLAYS = ("contention.csv", "repeat_load.csv")
BLOCKS = range(48)
type Row = dict[str, str]
type Table = dict[tuple[str, int, str, int], Row]


def read(path: Path, *, saved: bool = False) -> Table:
    """Identify each measurement by suite, block, method and load."""
    table: Table = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            method = row["method"]
            if saved and (
                row["suite"] not in SUITES or method not in METHODS[path.stem]
            ):
                continue
            key = (row["suite"], int(row["block"]), method, int(row.get("load", 0)))
            if key in table:
                raise ValueError(key)
            table[key] = row
    return table


def total(row: Row) -> int:
    """Include construction every time."""
    return int(row["setup_ns"]) + int(row["query_ns"])


def check(original: Table, memory: Table, timed: Table) -> None:
    """Require identical inputs and both load conditions in every block."""
    if len(original) != 384 or original.keys() != memory.keys() or len(timed) != 768:
        raise ValueError("Incomplete word trials")
    for (suite, k, method, load), row in original.items():
        records = [
            row,
            memory[(suite, k, method, load)],
            *(timed[(suite, k, method, v)] for v in (0, 1)),
        ]
        if len({(r["seed"], r["queries"]) for r in records}) != 1:
            raise ValueError(records)
        if records[2]["order"] != records[3]["order"]:
            raise ValueError("Different method order across conditions")


def ratio(label: str, a: list[int], b: list[int]) -> None:
    """Adjust for both paired load tests and the serial replay."""
    ratios = [x / y for x, y in zip(a, b, strict=True)]
    low, high = interval(ratios, len(SUITES) * (5 * len(REPLAYS) + 1))
    print(
        f"{label}: {median(ratios):.4f} [{low:.4f}, {high:.4f}], {sum(v < 1 for v in ratios)} below 1"
    )


def summary(folder: Path, replay: str) -> None:
    """Keep original wall time separate from the memory and load replays."""
    original = {
        key: r
        for name in METHODS
        for key, r in read(ROOT / f"{name}.csv", saved=True).items()
    }
    memory = read(folder / "memory.csv")
    timed = read(folder / replay)
    print(replay)
    check(original, memory, timed)
    for load in (0, 1):
        runs = [r for r in timed.values() if int(r["load"]) == load]
        print(
            "load",
            load,
            "other busy logical CPUs",
            median(float(r["other_cores"]) for r in runs),
            "sibling",
            median(float(r["sibling_busy"]) for r in runs),
            "thread/wall",
            median(int(r["cpu_ns"]) / total(r) for r in runs),
        )
    for suite in SUITES:
        print(suite)
        search, closure = METHODS["words" if suite == "words_implied" else "reuse"]
        times = {}
        for method in (search, closure):
            mem = [memory[(suite, k, method, 0)] for k in BLOCKS]
            print(
                method,
                "index, build peak, query peak bytes",
                *(
                    median(int(r[field]) for r in mem)
                    for field in ("index_bytes", "build_peak_bytes", "query_peak_bytes")
                ),
            )
            for tag, data, load in (
                ("original", original, 0),
                ("solo", timed, 0),
                ("loaded", timed, 1),
            ):
                rows = [data[(suite, k, method, load)] for k in BLOCKS]
                values = [total(r) for r in rows]
                print(
                    tag,
                    "ms setup, query, total",
                    *(
                        f"{median(int(r[field]) for r in rows) / 1e6:.3f}"
                        for field in ("setup_ns", "query_ns")
                    ),
                    f"{median(values) / 1e6:.3f}",
                )
                times[(tag, method)] = values
            ratio("loaded/solo", times[("loaded", method)], times[("solo", method)])
        for tag in ("solo", "loaded"):
            ratio(tag + " search/closure", times[(tag, search)], times[(tag, closure)])
        ratio(
            "change in ratio",
            [
                a * b
                for a, b in zip(
                    times[("loaded", search)], times[("solo", closure)], strict=True
                )
            ],
            [
                a * b
                for a, b in zip(
                    times[("solo", search)], times[("loaded", closure)], strict=True
                )
            ],
        )


def serial(folder: Path) -> None:
    """Summarize the final replay without any background workers."""
    runs = read(folder / "serial.csv")
    memory = read(folder / "memory.csv")
    if memory.keys() != runs.keys() or any(
        (r["seed"], r["queries"]) != (memory[k]["seed"], memory[k]["queries"])
        for k, r in runs.items()
    ):
        raise ValueError("Inconsistent serial replay")
    print("serial.csv")
    for field in ("other_cores", "sibling_busy"):
        print(field, median(float(r[field]) for r in runs.values()))
    print("thread/wall", median(int(r["cpu_ns"]) / total(r) for r in runs.values()))
    for name in SUITES:
        times = []
        for method in METHODS["words" if name == "words_implied" else "reuse"]:
            rows = [runs[(name, k, method, 0)] for k in BLOCKS]
            times.append([total(r) for r in rows])
            print(
                name,
                method,
                "ms setup, query, total",
                *(
                    median(int(r[field]) for r in rows) / 1e6
                    for field in ("setup_ns", "query_ns")
                ),
                median(times[-1]) / 1e6,
            )
        ratio("serial search/closure", times[0], times[1])


if __name__ == "__main__":
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    for filename in REPLAYS:
        summary(directory, filename)
    serial(directory)
