"""Reproduce the comparisons from the shared English Wikipedia files."""

from __future__ import annotations

import argparse
import os
import subprocess
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT

from . import audit, eight, prepare, report, sweep
from .prepare import HOME, TASKS, WORK
from .scope import coordinates, other

if TYPE_CHECKING:
    from pathlib import Path


def compile_program(program: str) -> Path:
    """Build into the ignored workspace with one common source enumerator."""
    name = program.rsplit("/", maxsplit=1)[-1]
    path = WORK / name
    flags = ["-fopenmp"] if name == "order" else []
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-pedantic",
            *flags,
            HOME / f"{program}.cpp",
            "-o",
            path,
        ],
        check=True,
    )
    return path


def run_table(exe: Path, args: list[str | Path], out: str, counts: str) -> None:
    """Keep large per-query observations separate from checked summaries."""
    with (WORK / out).open("wb") as results, (WORK / counts).open("wb") as sizes:
        subprocess.run(
            [exe, *args],
            stdout=results,
            stderr=sizes,
            check=True,
            env={"OMP_NUM_THREADS": "6", **os.environ},
        )


def original() -> None:
    """Index precisely the projections required for the original comparisons."""
    exe = compile_program("views")
    for task in TASKS:
        run_table(
            exe, [task, WORK / f"{task}.query", ROOT], task + ".result", task + ".size"
        )
    report.main()
    audit.audit()


def subsets() -> None:
    """Separate calculation by masks, including the larger two collections."""
    exe = compile_program("order")
    for task in TASKS:
        for s in range(3):
            stem = task + str(s)
            run_table(
                exe,
                [task, str(s), WORK / f"{task}.query", ROOT, WORK / f"{stem}.views"],
                stem + ".subsets",
                stem + ".counts",
            )


def census() -> None:
    """Compare sizes of exact products on the unqueried training groups."""
    exe = compile_program("factor")
    for task, s in [("mass", 0), ("mobility", 0), ("meaning", 0), ("meaning", 2)]:
        run_table(
            exe,
            [task, str(s), "20", ROOT],
            f"{task}.factor{s}",
            f"{task}.factorsize{s}",
        )


def scope() -> None:
    """Widen from a single Mass to complete articles and verify collision sets."""
    exe = compile_program("scope/scope")
    result = subprocess.run(
        [exe, ROOT, WORK / "members.tsv"], capture_output=True, text=True, check=True
    )
    other.save("scope.tsv", result.stdout.splitlines())
    other.save("members.sha256", [report.sha(WORK / "members.tsv").rstrip()])
    other.run()
    coordinates.run()


if __name__ == "__main__":
    actions = {
        "prepare": prepare.main,
        "original": original,
        "subsets": subsets,
        "census": census,
        "check": sweep.main,
        "eight": eight.run,
        "scope": scope,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", choices=actions)
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    for name, action in actions.items():
        if args.step is None or args.step == name:
            print(name, flush=True)
            action()
