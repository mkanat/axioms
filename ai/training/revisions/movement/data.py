"""Address observations by split and cohort. Preserve the corpus's token spacing."""

from __future__ import annotations

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

HERE = Path(__file__).parent
SOURCE = Path("tmp/symbols/revisions")
WORK = SOURCE / "movement"
COHORTS = ("leads", "pairs")
SPLITS = ("dev", "train", "test")

type Words = tuple[str, ...]


class Reference(NamedTuple):
    """A reference to the two paragraphs in the public snapshots."""

    page: int
    revision: int
    old_row: int
    new_row: int


class Pair(NamedTuple):
    """Paragraphs in the two versions."""

    ref: Reference
    old: Words
    new: Words


class Pieces(NamedTuple):
    """Two Collections keep their internal order and change relative position."""

    u: Words
    x: Words
    m: Words
    y: Words
    v: Words
    p: Words
    n: Words
    q: Words

    @property
    def old(self) -> Words:
        """Original order and surrounding Masses."""
        return self.u + self.x + self.m + self.y + self.v

    @property
    def new(self) -> Words:
        """Changed order and surrounding Masses."""
        return self.p + self.y + self.n + self.x + self.q

    @property
    def original_order(self) -> Words:
        """Change the surround but keep the old order."""
        return self.p + self.x + self.n + self.y + self.q

    @property
    def original_surround(self) -> Words:
        """Change the order but keep the old surround."""
        return self.u + self.y + self.m + self.x + self.v

    @property
    def facing(self) -> Words:
        """Exchange only the two immediately facing Masses."""
        a = (*self.x[:-1], self.y[0])
        b = (self.x[-1], *self.y[1:])
        return self.p + a + self.n + b + self.q


class Observation(NamedTuple):
    """Starting positions, original flanks and the two pieces crossing."""

    ref: Reference
    i: int
    j: int
    left: Words
    right: Words
    parts: Pieces


def parse(fields: Sequence[str]) -> Observation:
    """Read one observation, including any empty connecting strings."""
    if len(fields) != 16:
        raise ValueError("Incorrect observation columns")
    ref = Reference(*map(int, fields[:4]))
    left, right, *inside = [tuple(s.split()) for s in fields[6:]]
    return Observation(
        ref, int(fields[4]), int(fields[5]), left, right, Pieces(*inside)
    )


def pairs(lines: Iterable[str]) -> Iterator[Pair]:
    """Read the shared tab-separated format."""
    for line in lines:
        fields = line.rstrip("\n").split("\t")
        if len(fields) != 6:
            raise ValueError("Incorrect paragraph columns")
        yield Pair(
            Reference(*map(int, fields[:4])),
            tuple(fields[4].split()),
            tuple(fields[5].split()),
        )


def observations(lines: Iterable[str]) -> Iterator[Observation]:
    """Read observation records in source order."""
    for line in lines:
        yield parse(line.rstrip("\n").split("\t"))


def build(directory: Path, program: str) -> Path:
    """Compile one C++20 helper next to its temporary data."""
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / program
    with TemporaryDirectory(dir=directory) as tmp:
        binary = Path(tmp) / program
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / (program + ".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        binary.replace(output)
    return output


def extract(source: Path, destination: Path, directory: Path = WORK) -> None:
    """Find crossing blocks in paired paragraphs, keeping counts for replay."""
    observer = build(directory, "observe")
    with TemporaryDirectory(dir=directory) as tmp:
        file = Path(tmp) / "observations"
        log = Path(tmp) / "counts"
        whole = Path(tmp) / "whole"
        with source.open("rb") as f, file.open("wb") as out, log.open("wb") as report:
            subprocess.run(
                [observer, whole], stdin=f, stdout=out, stderr=report, check=True
            )
        whole.replace(destination.with_suffix(".whole"))
        file.replace(destination)
        log.replace(destination.with_suffix(".counts"))
