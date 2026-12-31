"""Measure complete held-out spans found verbatim in training paragraphs."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT

CODE = Path(__file__).parent
REPORTS = (".rows", ".six", ".starts")


def compile_scan(program: str, destination: Path) -> Path:
    """Build one independent C++20 search in the working directory."""
    executable = destination / program
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            CODE / f"{program}.cpp",
            "-o",
            executable,
        ],
        check=True,
    )
    return executable


def run(split: str, root: Path = ROOT) -> None:
    """Search every training position, saving only compact witness locations."""
    workspace = root / "prose"
    directory = workspace / "overlap"
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as temp:
        work = Path(temp)
        prefix = work / split
        subprocess.run(
            [
                compile_scan("scan", work),
                root / "links" / "index",
                workspace / split,
                prefix,
            ],
            check=True,
        )
        for suffix in REPORTS:
            prefix.with_suffix(suffix).replace(directory / (split + suffix))


def query(source: Path, destination: Path, root: Path = ROOT) -> None:
    """Map each supplied six-token Collection to its first training occurrence."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        work = Path(temp)
        subprocess.run(
            [
                compile_scan("scan", work),
                root / "links" / "index",
                source,
                work / "matches",
                "--queries",
            ],
            check=True,
        )
        (work / "matches").replace(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("split", choices=("dev", "test"), nargs="?")
    action.add_argument("--queries", nargs=2, type=Path, metavar=("INPUT", "OUTPUT"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    if args.queries:
        query(args.queries[0], args.queries[1], base)
    elif args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    else:
        run(args.split, base)
