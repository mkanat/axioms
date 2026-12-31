"""Reconstruct one direct and two successive changed-origin inventories."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from typing import NamedTuple

from ai.training.descriptions.meaning.prepare import HERE, WORK, prepare


class Rule(NamedTuple):
    """Set a ballot and minimum evidence after choosing its strongest pair."""

    mode: str
    pages: int = 3
    origins: int = 2
    position: int = 2
    both: bool = True


MAIN = Rule("fraction")
EXTRA = {
    "ordered": Rule("ordered"),
    "varied": Rule("varied"),
    "same": Rule("same"),
    "articles": Rule("articles"),
    "joined": Rule("joined"),
    "anywhere": Rule("anywhere"),
    "unrestricted": Rule("anywhere", 2, 1, 1),
    "oneway": Rule("fraction", both=False),
    "two": Rule("fraction", 2),
    "five": Rule("fraction", 5, 3, 3),
}


def build(name: str, work: Path = WORK) -> Path:
    """Compile one C++20 program in the workspace beside the scratch files."""
    work.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=work) as folder:
        target = Path(folder) / "program"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / (name + ".cpp"),
                "-o",
                target,
            ],
            check=True,
        )
        return target.replace(work / name)


def run(program: Path, *args: str | int | Path) -> None:
    """Show the complete inputs before starting the next operation."""
    t = monotonic()
    print(program.name, *args, flush=True)
    subprocess.run([program, *map(str, args)], check=True)
    print(f"{monotonic() - t:.2f}s", flush=True)


def elect(directory: Path, step: str, name: str, rule: Rule) -> None:
    """Choose partners from the same articles under a fixed comparison."""
    run(
        directory.parent / "elect",
        rule.mode,
        directory / step,
        directory / (step + "." + name),
        rule.pages,
        rule.origins,
        rule.position,
        int(rule.both),
        directory / (step + ".f"),
    )


def evaluate(
    directory: Path, step: str, fold: int, phase: int, *, alternatives: bool = False
) -> None:
    """Add exposures from this exact group of articles and publish its choices."""
    base = directory.parent
    run(base / "elect", "count", directory, fold, phase, directory / step)
    run(
        base / "counts", directory, directory / step, 0, fold, directory / (step + ".f")
    )
    elect(directory, step, "fraction", MAIN)
    if alternatives:
        for key, rule in EXTRA.items():
            elect(directory, step, key, rule)


def discover(directory: Path, *, alternatives: bool = True) -> None:
    """Fit no weights. Query the same row positions with varying origins."""
    writer = directory.parent / "align"
    run(writer, directory, directory, 1)
    evaluate(directory, "A", 0, 1)
    run(writer, directory, directory, 2, directory / "A.fraction")
    evaluate(directory, "AB", 1, 1)
    evaluate(directory, "B", 1, 2)
    run(
        writer,
        directory,
        directory,
        3,
        directory / "B.fraction",
        directory / "A.fraction",
        directory / "AB.fraction",
    )
    for phase in (1, 2, 3):
        evaluate(
            directory, f"p{phase}", 2, phase, alternatives=alternatives and phase != 2
        )
    run(directory.parent / "publish", directory, directory / "edges.tsv")


def main() -> None:
    """Use only the designated training source. Rehearse on the development rows."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("dev", "train"))
    parser.add_argument(
        "--encoded",
        action="store_true",
        help="use a previously prepared vocabulary and paired rows",
    )
    parser.add_argument("--quick", action="store_true", help="skip control ballots")
    a = parser.parse_args()
    for command in ("align", "elect", "counts", "publish"):
        build(command)
    directory = WORK / a.source
    if not a.encoded:
        prepare(a.source, directory)
    discover(directory, alternatives=not a.quick)


if __name__ == "__main__":
    main()
