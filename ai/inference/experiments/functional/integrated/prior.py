"""Repeat the six fixed searches accompanying the adaptive baseline."""

from __future__ import annotations

import csv
import io
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ai.inference.experiments.functional.multiple import compare

SOURCES = {
    "algebra": "fit",
    "cascade": "cascade",
    "clusters": "clusters",
    "dictionary": "dictionary",
    "regions": "search",
    "tree": "tree",
}
OUT = Path("tmp/fc-prior")
INPUTS = sorted(Path("tmp/fc-holdout").glob("*.bin"))


def measure(method: str) -> dict[str, int]:
    """Build and run one search, applying the original packed fallback."""
    directory = Path(compare.__file__).parent / method
    binary = OUT / method
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            directory / (SOURCES[method] + ".cpp"),
            "-o",
            binary,
            "-lzstd",
        ],
        check=True,
    )
    raw = subprocess.check_output(["prlimit", "--as=1500000000", "--", binary, *INPUTS])
    if method == "clusters":
        raw = subprocess.check_output(
            [sys.executable, directory / "summary.py"], input=raw
        )
    (OUT / f"{method}.csv").write_bytes(raw)
    sizes = {}
    for row in csv.DictReader(io.StringIO(raw.decode())):
        name = next(iter(row.values()))
        base, final = compare._cost(method, row)  # ruff: ignore[private-member-access]
        if (
            name in sizes
            or not 0 < final <= base <= int(row["packed"]) == Path(name).stat().st_size
        ):
            raise ValueError((method, name, base, final))
        sizes[name] = final
    if sorted(sizes) != list(map(str, INPUTS)):
        raise ValueError(method)
    return sizes


def main() -> None:
    """Print the six payload sizes for each of the 24 new lists."""
    if len(INPUTS) != 24:
        raise ValueError("Expected exactly 24 held-out files")
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(measure, SOURCES))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["input", *SOURCES])
    for path in INPUTS:
        writer.writerow([path, *(sizes[str(path)] for sizes in results)])


if __name__ == "__main__":
    main()
