"""Run fixed compiler inputs, serially on one core, with fresh processes."""

from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from random import Random

METHODS = ("sort", "bucket", "hash")
CASES = ("words", "copies", "connected", "hub")
BLOCKS = 16
HUB_METHODS = ("direct", "hash")
HUB_BLOCKS = 12


def run(binary: Path, source: Path, output: Path, *, hub: bool = False) -> None:
    """Acquire a shared machine lock per block and shuffle the inputs and methods."""
    rng = Random(84671)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Schedule.
    cases = ("hub",) if hub else CASES
    methods = HUB_METHODS if hub else METHODS
    checks: dict[str, list[str]] = {}
    with output.open("x", encoding="utf-8", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(
            [
                "block",
                "order",
                "input",
                "method",
                "entities",
                "decisions",
                "pairs",
                "groups",
                "edges",
                "bytes",
                "pairs_ns",
                "total_ns",
                "peak_kib",
                "checksum",
            ]
        )
        for block in range(HUB_BLOCKS if hub else BLOCKS):
            commands = [
                arg
                for case in rng.sample(cases, len(cases))
                for method in rng.sample(methods, len(methods))
                for arg in (case, method)
            ]
            # Keep all methods adjacent without locking the machine
            # while generating a schedule or writing results.
            result = subprocess.run(
                [
                    "flock",
                    str(Path(tempfile.gettempdir()) / "axioms-compiler-bench.lock"),
                    "taskset",
                    "-c",
                    "7",
                    "timeout",
                    "120s",
                    "prlimit",
                    "--as=3221225472",
                    "--",
                    "bash",
                    "-ec",
                    'while (( $# )); do "$BIN" "$1" "$2" < "$SOURCE"; shift 2; done',
                    "run",
                    *commands,
                ],
                env={"BIN": str(binary.resolve()), "SOURCE": str(source.resolve())},
                capture_output=True,
                text=True,
                check=True,
            )
            lines = result.stdout.splitlines()
            if len(lines) * 2 != len(commands):
                raise RuntimeError("Incomplete result")
            for i, line in enumerate(lines):
                row = line.split(",")
                outcome = row[2:7] + row[-1:]
                if (
                    row[:2] != commands[2 * i : 2 * i + 2]
                    or checks.setdefault(row[0], outcome) != outcome
                ):
                    raise ValueError(row)
                out.writerow([block, i, *row])
            file.flush()
            print("Finished", block, flush=True)


if __name__ == "__main__":
    run(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        Path(sys.argv[3]),
        hub=sys.argv[4:] == ["hub"],
    )
