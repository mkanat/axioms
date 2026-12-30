"""Serial trials on prepared snapshot inputs. Run under taskset and prlimit."""

from __future__ import annotations

import csv
import fcntl
import os
import subprocess
import sys
from pathlib import Path
from random import Random
from time import perf_counter_ns
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from _csv import Writer

MODES = {"search": "0", "lists": "1024", "dfs": "dfs"}
INPUTS = ["words", "copies", "connected"]
DRAWS = 32


class Block(NamedTuple):
    """Methods in a block share the inputs and question."""

    name: str
    phase: str
    index: int
    question: list[str]


def _trial(root: Path, mode: str, spec: Block, build: Writer, query: Writer) -> None:
    name, phase, block, question = spec
    src = root / f"{name}.csv"
    tsv = root / f"{name}.tsv"
    snap = root / f"trial-{name}-{mode}.space"
    if phase == "build":
        report = subprocess.check_output(
            [root / "compile", src, snap, MODES[mode]],
            text=True,
            timeout=40,
        )
        if block >= 0:
            build.writerow([name, block, mode, *report.strip().split(",")])
        with snap.open("rb") as file:
            os.fsync(file.fileno())
        return
    command = [str(root / "native"), str(snap)]
    if phase == "batch":
        t = perf_counter_ns()
        report = subprocess.check_output(
            [*command, "--batch", str(tsv)], text=True, timeout=30
        )
        wall = perf_counter_ns() - t
        if block >= 0:
            query.writerow(
                [
                    name,
                    block,
                    mode,
                    "batch",
                    *report.strip().split(","),
                    wall,
                ]
            )
        return
    # Discard only cached pages belonging to our private trial file.
    with snap.open("rb") as file:
        os.posix_fadvise(file.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
    for kind in ("advised", "repeat"):
        t = perf_counter_ns()
        result = subprocess.check_output(
            [*command, *question[:3]], text=True, timeout=15
        )
        wall = perf_counter_ns() - t
        if result.strip() != question[3]:
            raise ValueError(question)
        if block >= 0:
            query.writerow([name, block, mode, kind, 1, "", "", "", wall])


def run(root: Path, output: Path, lock: Path) -> None:
    """Release the shared lock after each block for the other experiments."""
    rng = Random(15561)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Trial order.
    output.mkdir(exist_ok=True)
    with (
        lock.open("ab") as guard,
        (output / "builds.csv").open("x", newline="", encoding="utf-8") as builds,
        (output / "lookups.csv").open("x", newline="", encoding="utf-8") as lookups,
    ):
        build = csv.writer(builds, lineterminator="\n")
        query = csv.writer(lookups, lineterminator="\n")
        build.writerow(
            [
                "case",
                "block",
                "mode",
                "entities",
                "facts",
                "pairs",
                "groups",
                "arrows",
                "incomplete",
                "bytes",
                "peak_kib",
                "labels_ns",
                "components_ns",
                "graph_ns",
                "lists_ns",
                "save_ns",
            ]
        )
        query.writerow(
            [
                "case",
                "block",
                "mode",
                "kind",
                "queries",
                "open_ns",
                "query_ns",
                "peak_kib",
                "wall_ns",
            ]
        )
        for name in INPUTS:
            tsv = root / f"{name}.tsv"
            lines = tsv.read_text(encoding="utf-8").splitlines()
            for phase, count in (("build", 8), ("batch", DRAWS), ("one", DRAWS)):
                print(name, phase, flush=True)
                for block in range(-1, count):
                    fcntl.flock(guard, fcntl.LOCK_EX)
                    question = rng.choice(lines).split("\t")
                    for mode in rng.sample(list(MODES), len(MODES)):
                        _trial(
                            root,
                            mode,
                            Block(name, phase, block, question),
                            build,
                            query,
                        )
                    builds.flush()
                    lookups.flush()
                    fcntl.flock(guard, fcntl.LOCK_UN)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
