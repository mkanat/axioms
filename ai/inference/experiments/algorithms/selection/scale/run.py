"""Run the fixed Linux capacity checks in separate, memory-limited processes."""

from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path
from random import Random


def run(binary: Path, source: Path, output: Path) -> None:
    """One warm-up and 48 repetitions of each input. Stop on any failure."""
    rng = Random(59897)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Schedule.
    with output.open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "block",
                "order",
                "method",
                "decisions",
                "pairs",
                "groups",
                "edges",
                "list_entries",
                "queries",
                "graph_ns",
                "lists_ns",
                "query_ns",
                "peak_kib",
            ]
        )
        for block in range(-1, 48):
            for pos, mode in enumerate(rng.sample(("chain", "words", "lists"), 3)):
                # Also cap the process before the dynamic loader starts.
                command = [
                    "prlimit",
                    "--as=2147483648",
                    "--",
                    str(binary.resolve()),
                    mode,
                ]
                with source.open("rb") as feed:
                    result = subprocess.run(
                        command,
                        stdin=feed,
                        stdout=subprocess.PIPE,
                        text=True,
                        timeout=30,
                        check=True,
                    )
                if block >= 0:
                    writer.writerow([block, pos, *result.stdout.strip().split(",")])
                    f.flush()


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
