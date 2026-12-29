"""Replay each word batch alone and alongside two other word benchmarks."""

from __future__ import annotations

import csv
import gc
import os
import sys
from itertools import starmap
from multiprocessing import get_context
from pathlib import Path
from random import Random
from time import perf_counter_ns, thread_time_ns
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.selection import reuse, words
from ai.inference.experiments.algorithms.selection.memory import METHODS, ROOT

if TYPE_CHECKING:
    from multiprocessing.connection import Connection

    from ai.inference.experiments.algorithms.benchmark import Setup
    from ai.inference.experiments.algorithms.cases import Case


def background(path: Path, cpu: int, conn: Connection) -> None:
    """Run complete cycles of both index types on another physical core."""
    os.sched_setaffinity(0, {cpu})
    generate, methods = reuse.suites(cases.words(path))["reuse_one"]
    case = generate(18020 + cpu)
    conn.send("ready")
    while conn.recv():
        started = False
        while not conn.poll():
            for name in METHODS["reuse"]:
                model = methods[name](case)
                list(starmap(model.answer, case.questions))
                del model
                if not started:
                    conn.send("ready")
                    started = True
        conn.recv()
        conn.send("ready")


def usage() -> list[tuple[int, int]]:
    """Sample busy and total ticks for all logical CPUs."""
    result = []
    for line in Path("/proc/stat").read_text(encoding="ascii").splitlines()[1:]:
        if not line.startswith("cpu"):
            break
        ticks = list(map(int, line.split()[1:9]))
        total = sum(ticks)
        result.append((total - ticks[3] - ticks[4], total))
    return result


def trial(case: Case, setup: Setup, expected: str) -> tuple[int, int, int]:
    """Time setup and answering with wall time plus total thread CPU time."""
    gc.collect()
    cpu = thread_time_ns()
    start = perf_counter_ns()
    model = setup(case)
    ready = perf_counter_ns()
    answers = list(starmap(model.answer, case.questions))
    end = perf_counter_ns()
    elapsed = thread_time_ns() - cpu
    masks = "".join(str(sum(1 << (v + 1) for v in ans)) for ans in answers)
    if masks != expected:
        raise ValueError("Replay disagrees with the original trial")
    return ready - start, end - ready, elapsed


def pressure(pipes: list[Connection], *, active: bool) -> None:
    """Wait for both workers to start computing or to finish and sleep."""
    for pipe in pipes:
        pipe.send(active)
    for pipe in pipes:
        pipe.recv()


def schedule(path: Path, output: Path, pipes: list[Connection]) -> None:
    """Randomize the order of load conditions and algorithms within each block."""
    rows = cases.words(path)
    suites = {**reuse.suites(rows), **words.suites(rows)}
    records = []
    for experiment, methods in METHODS.items():
        with (ROOT / f"{experiment}.csv").open(newline="", encoding="utf-8") as f:
            records.extend(
                (r, methods)
                for r in csv.DictReader(f)
                if r["method"] == methods[0]
                and (experiment == "reuse" or r["suite"] == "words_implied")
            )
    rng = Random(713172)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Seeded timing order.
    rng.shuffle(records)
    with output.open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "suite",
                "block",
                "seed",
                "queries",
                "first_load",
                "load",
                "order",
                "method",
                "setup_ns",
                "query_ns",
                "cpu_ns",
                "other_cores",
                "sibling_busy",
            ]
        )
        for idx, (row, methods) in enumerate([records[0], *records]):
            generate, choices = suites[row["suite"]]
            case = generate(int(row["seed"]))
            order = rng.sample(methods, 2)
            first = rng.randrange(2)
            for load in (first, 1 - first) if pipes else (0,):
                if load:
                    pressure(pipes, active=True)
                try:
                    before = usage()
                    times = [trial(case, choices[m], row["masks"]) for m in order]
                    other, sibling = activity(before, usage())
                finally:
                    if load:
                        pressure(pipes, active=False)
                if idx:
                    for position, method in enumerate(order):
                        writer.writerow(
                            [
                                row["suite"],
                                row["block"],
                                row["seed"],
                                len(case.questions),
                                first if pipes else 0,
                                load,
                                position,
                                method,
                                *times[position],
                                other,
                                sibling,
                            ]
                        )
                    f.flush()


def activity(
    before: list[tuple[int, int]], after: list[tuple[int, int]]
) -> tuple[float, float]:
    """Estimate concurrent activity outside the timed CPU over the pair."""
    (cpu,) = os.sched_getaffinity(0)
    topology = Path(f"/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list")
    (sibling,) = set(map(int, topology.read_text(encoding="ascii").split(","))) - {cpu}
    total = sum(t - u for (_, t), (_, u) in zip(after, before, strict=True)) / len(
        before
    )
    busy = [(a - b) / total for (a, _), (b, _) in zip(after, before, strict=True)]
    return round(sum(busy) - busy[cpu], 3), round(busy[sibling], 3)


def run(path: Path, output: Path, cores: list[int]) -> None:
    """Keep the same worker processes resident during both conditions."""
    ctx = get_context("spawn")
    links = [ctx.Pipe() for _ in cores]
    pipes = [parent for parent, _ in links]
    workers = [
        ctx.Process(target=background, args=(path, cpu, child), daemon=True)
        for cpu, (_, child) in zip(cores, links, strict=True)
    ]
    for worker, (_, child) in zip(workers, links, strict=True):
        worker.start()
        child.close()
    for pipe in pipes:
        pipe.recv()
    schedule(path, output, pipes)
    for pipe in pipes:
        pipe.send(None)
    for worker in workers:
        worker.join()
        if worker.exitcode:
            raise RuntimeError("Background benchmark failed")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), list(map(int, sys.argv[3:])))
