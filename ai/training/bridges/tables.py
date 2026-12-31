"""Prepare only the positions available for proposing a transfer."""

from __future__ import annotations

import mmap
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.sets import STUDY, read
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Iterable

PG = ROOT / "pg19"
SIGNS = (-1, 1)


class Books(NamedTuple):
    """The cut follows a complete book in training order."""

    ids: list[str]
    starts: list[int]
    cut: int

    @classmethod
    def find(cls, index: Index) -> Books:
        """Check the metadata against actual row starts and word counts."""
        words = rows = cut = 0
        ids = []
        starts = [2]
        with (PG / "books.tsv").open(encoding="utf-8") as f:
            for line in f:
                split, name, count, length, _ = line.split()
                if split != "train":
                    continue
                ids.append(name)
                rows += int(count)
                words += int(length)
                if index.starts[rows] != words + rows + 2:
                    raise ValueError("Inconsistent lengths")
                starts.append(index.starts[rows])
                if not cut and words >= 100_000_000:
                    cut = len(ids)
        if not 0 < cut < len(ids) or starts[-1] != len(index.text):
            raise ValueError("Missing split")
        return cls(ids, starts, cut)


def centers() -> set[str]:
    """Prepare the same evidence for both panels."""
    return {x for name in STUDY for group in read(name) for x in group.words}


def numbers(file: Path, data: Iterable[int]) -> None:
    """Write ordered document limits or word IDs."""
    with file.open("w", encoding="utf-8") as f:
        f.writelines(f"{x}\n" for x in data)


def build(label: str, source: Path, index: Index, starts: Iterable[int]) -> None:
    """Write the input IDs and calculate signed neighbor totals."""
    words = OUT / f"{label}.centers"
    books = OUT / f"{label}.starts"
    numbers(words, sorted(index.ids[x] for x in centers()))
    numbers(books, starts)
    subprocess.run(
        [
            OUT / "neighbors",
            source / "index" / "text",
            words,
            books,
            OUT / f"{label}.cells",
        ],
        check=True,
    )


class Observation(NamedTuple):
    """Keep one real witness for every position."""

    count: int
    books: int
    first: int


type Side = dict[str, Observation]


class Cells:
    """Access the sets of positions by word and sign."""

    def __init__(self, folder: Path, name: str, index: Index) -> None:
        """Read only the header of each row when opening the table."""
        with (folder / f"{name}.cells").open("rb") as f:
            self.data = memoryview(
                mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            ).cast("I")
        self.words = index.words
        self.stops: dict[tuple[str, int], tuple[int, int]] = {}
        self.totals: dict[str, int] = {}
        pos = 0
        while pos < len(self.data):
            x, n, a, b = self.data[pos : pos + 4]
            pos += 4
            w = self.words[x]
            if w in self.totals:
                raise ValueError("Duplicate origin")
            self.totals[w] = n
            for sign, width in ((-1, a), (1, b)):
                self.stops[(w, sign)] = (pos, pos + 4 * width)
                pos += 4 * width
        if pos != len(self.data):
            raise ValueError("Truncated position table")

    def side(self, x: str, sign: int) -> Side:
        """Recover witnesses sharing one origin."""
        a, b = self.stops[(x, sign)]
        result = {}
        for i in range(a, b, 4):
            y, n, k, pos = self.data[i : i + 4]
            result[self.words[y]] = Observation(n, k, pos)
        if sum(r.count for r in result.values()) != self.totals[x]:
            raise ValueError("Wrong number of signed observations")
        return result


if __name__ == "__main__":
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("neighbors.cpp"),
            "-o",
            OUT / "neighbors",
        ],
        check=True,
    )
    t = Index(TATOEBA / "index")
    build("a", TATOEBA, t, t.starts)
    p = Index(PG / "index")
    whole = Books.find(p)
    build("b", PG, p, whole.starts[: whole.cut + 1])
    print("A, B and C", len(t.starts) - 1, whole.cut, len(whole.ids) - whole.cut)
