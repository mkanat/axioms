"""Check every recorded strong step from its witness without recounting every vote."""

from __future__ import annotations

import argparse
import subprocess
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.write.checks.audit import (
    EDITIONS,
    OUT,
    TRANSFERS,
    inputs,
)

COLUMNS = [
    "all",
    "steps",
    "fallback",
    "end",
    "changes",
    "straddle",
    "clipped",
    "matches",
    "partial_matches",
    "changed",
    "repeated",
    "same_copy",
    "repeat_distinct",
    "later",
    "unmarked",
]


def build(path: Path) -> Path:
    """Compile the checker with only its own training enumerator."""
    source = Path(__file__).with_suffix(".cpp")
    binary = path / "sites"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            source,
            "-o",
            binary,
        ],
        check=True,
    )
    return binary


def verify(folder: Path, direction: str, splits: list[str]) -> None:
    """Read one training corpus and the sealed prompt and reply pairs."""
    args = [folder / "sites", folder / "training"]
    lengths: list[int] = []
    for name in splits:
        _, n = inputs(direction, name, folder, complete=False)
        lengths.append(n)
        base = OUT.parent / direction
        args.extend((base / f"{name}.requests", base / f"{name}.tsv"))
    report = subprocess.check_output(args, text=True)
    for split, n, result in zip(splits, lengths, report.splitlines(), strict=True):
        fields = result.split()
        if len(fields) != len(COLUMNS) or int(fields[0]) != n:
            raise ValueError("Unexpected ledger length or report structure")
        print(split, direction, *fields, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "task", choices=["dev", "test", "dev.start", "test.start", "probes.start"]
    )
    parser.add_argument("directions", nargs="*")
    parser.add_argument("--also-start", action="store_true")
    flags = parser.parse_args()
    if flags.also_start and flags.task.endswith(".start"):
        parser.error("Use --also-start with dev or test")
    sets = [flags.task]
    if flags.also_start:
        sets.append(flags.task + ".start")
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as work:
        temp = Path(work)
        build(temp)
        targets = flags.directions or (
            TRANSFERS
            if flags.task == "probes.start"
            else ["-".join(v) for v in permutations(EDITIONS, 2)]
        )
        print("split direction", *COLUMNS, flush=True)
        for pair in targets:
            verify(temp, pair, sets)
