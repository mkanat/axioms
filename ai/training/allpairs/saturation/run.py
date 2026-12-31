"""Compile and run exact pair closure on prepared training rows."""

from __future__ import annotations

import subprocess
from collections import Counter
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

type Rows = list[list[str]]


def compile_search(directory: str) -> Path:
    """Build the standard-library C++20 search."""
    binary = Path(directory) / "close"
    source = Path(__file__).with_name("close.cpp")
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-O3",
            str(source),
            "-o",
            str(binary),
        ],
        check=True,
    )
    return binary


def verify(rows: Rows, output: str) -> None:
    """Read each proof backwards, checking original observed positions."""
    level = 0
    x = y = ""
    for line in output.splitlines():
        fields = line.split()
        if fields[0] == "depth":
            if level > 0:
                raise ValueError("Unfinished trace")
            _, depth, x, y = fields
            level = int(depth)
        elif fields[0] == "step":
            k, i, a, j, b, d = map(int, fields[1:7])
            if k != level or i == j or d == 0 or min(i, a, j, b, a - d, b - d) < 0:
                raise ValueError("Invalid level or position")
            if (rows[i][a], rows[j][b]) != (x, y):
                raise ValueError("Broken proof chain")
            x, y = fields[7:]
            if (rows[i][a - d], rows[j][b - d]) != (x, y):
                raise ValueError("Missing signed witness")
            level -= 1
            if level == 0 and x != y:
                raise ValueError("Missing identity seed")
    if level > 0:
        raise ValueError("Unfinished trace")


def search(binary: Path, rows: Rows, *args: str) -> str:
    """Send already casefolded tokens and check any requested traces."""
    text = "".join(" ".join(row) + "\n" for row in rows)
    output = subprocess.run(
        [str(binary), *args], input=text, text=True, capture_output=True, check=True
    ).stdout
    verify(rows, output)
    return output


def run(binary: Path, corpus: str, *, boundaries: bool = False) -> None:
    """Count unavailable cross-row pairs independently before searching."""
    with Path("tmp/symbols", corpus, "train.txt").open(encoding="utf-8") as lines:
        rows = [line.casefold().split() for line in lines]
    counts = Counter(word for row in rows for word in set(row))
    if boundaries:
        if "<start>" in counts or "<end>" in counts:
            raise ValueError("Boundary collision")
        rows = [["<start>", *row, "<end>"] for row in rows]
    confined = sum(comb(sum(counts[x] == 1 for x in set(row)), 2) for row in rows)
    print(corpus, "with boundaries" if boundaries else "original")
    print("confined", confined)
    print(search(binary, rows, "--examples"), end="")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        executable = compile_search(directory)
        run(executable, "brown")
        run(executable, "books")
        run(executable, "brown", boundaries=True)
