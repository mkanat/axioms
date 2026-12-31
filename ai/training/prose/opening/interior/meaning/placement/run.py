"""Commit all donor proposals separately from evaluation of referent agreement."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from bisect import bisect_left
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.meaning.run import FOLDER as OLD
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import numbers
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.ledger import Tokens

HERE = Path(__file__).parent
FOLDER = OLD / "placement"


class Offers(NamedTuple):
    """Only visible header fields and the complete original proposal list."""

    number: int
    row: int
    cut: int
    width: int
    sites: memoryview[int]
    data: memoryview[int]

    def words(self, k: int) -> Tokens:
        """Locate the six positions supplied by a single training address."""
        j = bisect_left(self.sites, k)
        if j >= len(self.sites) or self.sites[j] != k:
            raise ValueError("Unrecorded training site")
        return tuple(self.data[7 * j + 1 : 7 * j + 7])


def records(path: Path) -> Iterator[Offers]:
    """Stream sorted openings, one variable-length block each."""
    data = numbers(path)
    p = 0
    prior = -1
    while p < len(data):
        number, row, cut, width, n = data[p : p + 5]
        p += 5
        end = p + 7 * n
        if number <= prior or end > len(data) or n < 2:
            raise ValueError("Broken sequence of proposals")
        prior = number
        yield Offers(number, row, cut, width, data[p:end:7], data[p:end])
        p = end


def run(split: str) -> None:
    """Record all proposals without consulting later positions or annotations."""
    root, opening, previous = directories("full")
    FOLDER.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=FOLDER) as name:
        temp = Path(name)
        exe = compile_cpp(HERE / "all.cpp", temp)
        dest = temp / f"{split}.offers"
        subprocess.run([exe, root, split, opening, previous, dest], check=True)
        dest.replace(FOLDER / dest.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
