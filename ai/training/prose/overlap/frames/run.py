"""Exchange one central Mass while preserving its context on both sides."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.overlap.pairs.audit import Answer

FRAME = Struct("<6I")
QUERY = Struct("<10I")
SITES = Struct("<7I")


class Frame(NamedTuple):
    """One pair of genuine uses, with absolute positions within the held split."""

    k: int
    row_a: int
    a: int
    row_b: int
    b: int
    sparse: int

    def spans(self) -> tuple[int, int, int]:
        """Use the nearest distinct origin and the two fixed more distant ones."""
        return self.k + 1, 8, 16

    def queries(self, words: memoryview[int]) -> Iterator[Answer]:
        """Ask for both assignments on each side, nearest intervening Mass first."""
        for d in self.spans():
            for step in (-1, 1):
                for pos, target in (
                    (self.a, self.a),
                    (self.b, self.b),
                    (self.a, self.b),
                    (self.b, self.a),
                ):
                    x, y = words[pos + step * d], words[target]
                    left, right = (x, y) if step == -1 else (y, x)
                    inner = tuple(words[pos + step * i] for i in range(1, self.k + 1))
                    yield (
                        d,
                        int(step < 0),
                        self.k,
                        left,
                        right,
                        *inner,
                        *((0,) * (5 - self.k)),
                    )


def frames(work: Path) -> Iterator[Frame]:
    """Read the structural sample in its fixed shuffled order."""
    for fields in read(FRAME, work / "sample"):
        yield Frame(*fields)


def queries(source: Path, work: Path) -> None:
    """Collect only the IDs needed by the training scan."""
    text = numbers(source / "text")
    with (work / "queries").open("wb") as out:
        for f in frames(work):
            for q in f.queries(text):
                out.write(QUERY.pack(*q))


def run(root: Path, split: str) -> None:
    """Save the selected placements and every first training witness."""
    directory = root / "prose" / "overlap" / "frames"
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as temp:
        stage = Path(temp)
        (stage / "frames").mkdir()
        subprocess.run(
            [compile_scan("frames/select", stage), root, split, stage / "sample"],
            check=True,
        )
        queries(root / "prose" / split, stage)
        subprocess.run(
            [
                compile_scan("frames/observe", stage),
                root / "links" / "index" / "text",
                stage / "queries",
                stage / "sites",
            ],
            check=True,
        )
        dest = directory / split
        dest.mkdir(exist_ok=True)
        for file in ("sample", "queries", "sites"):
            (stage / file).replace(dest / file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    run(base, args.split)
