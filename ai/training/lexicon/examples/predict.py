"""Save decisions for matching and writing, before scoring any assignment."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.lexicon.examples.compare import ending, passage
from ai.training.lexicon.examples.draw import OUT
from ai.training.lexicon.examples.positions import cases, table

if TYPE_CHECKING:
    from typing import TextIO

INVENTORY = (
    "alphabetic.tsv",
    "cues.tsv",
    "rows.tsv",
    "central.tsv",
    "origins.tsv",
    "exposure.bin",
)
TABLES = ("matrix", "early", "shared")


def write(stream: TextIO, n: int, values: dict[str, int]) -> None:
    """Write a named record. Votes are +1, -1 or zero for a tie."""
    if not stream.tell():
        print("n", *values, sep="\t", file=stream)
    print(n, *values.values(), sep="\t", file=stream)


def predict(work: Path, name: str, *, prefix: bool) -> None:
    """Read one integer window file and the book inventories in an isolated directory."""
    view = "prefix.tsv" if prefix else "full.tsv"
    with TemporaryDirectory(dir=work) as directory:
        stage = Path(directory)
        for file in (*INVENTORY, view, name + ".bin"):
            (stage / file).hardlink_to(work / file)
        with table(stage, name) as matrix:
            if prefix:
                with (work / f"end.{name}.tsv").open("w", encoding="ascii") as endings:
                    for case in cases(stage, prefix=True):
                        write(endings, case.n, ending(matrix, case))
            else:
                with (
                    (work / f"match.{name}.tsv").open("w", encoding="ascii") as match,
                    (work / f"support.{name}.tsv").open(
                        "w", encoding="ascii"
                    ) as support,
                ):
                    for case in cases(stage, prefix=False):
                        votes, counts = passage(matrix, case)
                        write(match, case.n, votes)
                        write(support, case.n, counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=TABLES)
    args = parser.parse_args()
    for source in TABLES:
        if not args.only or args.only == source:
            for left in (True, False):
                predict(OUT, source, prefix=left)
                print(source, "prefix" if left else "full", flush=True)
