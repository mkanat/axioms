"""Ask for exact placements of Collections in distinct training articles."""

from __future__ import annotations

import subprocess
from itertools import islice
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.parallel.articles.origins import END, OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.parallel.align import Row

type Key = tuple[str, str]
type Cells = dict[Key, int]
type Record = tuple[int, int, int]


def query(avoid: Row, sequence: Row) -> Key:
    """Match the case-folded training vocabulary while keeping punctuation."""
    return " ".join(avoid).casefold(), " ".join(sequence).casefold()


def build() -> Path:
    """Compile a bounded query on the existing position tables."""
    exe = OUT / "observe"
    OUT.mkdir(exist_ok=True, parents=True)
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("observe.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def run(folder: Path, indices: Sequence[Path], pages: Path) -> None:
    """Search the two qualifying training pages for each placement."""
    subprocess.run(
        [build(), folder / "keys", folder / "places", pages, *indices], check=True
    )


def write(folder: Path, expressions: Iterable[Key]) -> None:
    """Group equal requests and spell out both fields even if the first is empty."""
    folder.mkdir(exist_ok=True, parents=True)
    ordered = sorted(set(expressions))
    with (folder / "keys").open("w", encoding="utf-8") as f:
        for a, b in ordered:
            f.write(f"{a}\t{b}\n")
    print(folder, len(ordered), "distinct requests", flush=True)


def count(folder: Path, expressions: Iterable[Key]) -> None:
    """Collect witness counts with no reference to held-out paragraphs."""
    write(folder, expressions)
    run(
        folder,
        [part.directory for part in shards()],
        DEST / "locations" / "train" / "rows",
    )


class Entry(NamedTuple):
    """Pair a spelling and its prohibited origin with qualifying positions."""

    key: Key
    evidence: tuple[Record, ...]

    @classmethod
    def read(cls, source: str, line: str) -> Entry:
        """Validate the number and independence of the records."""
        left, right = source.rstrip("\n").split("\t")
        n, *words = map(int, line.split())
        if n not in {0, 1, 2} or len(words) != 3 * n:
            raise ValueError("Invalid position count")
        rows = tuple(
            (words[i], words[i + 1], words[i + 2]) for i in range(0, len(words), 3)
        )
        if len(rows) == 2 and rows[0][0] == rows[1][0]:
            raise ValueError("Need two separate articles")
        return cls((left, right), rows)

    def check(self, articles: Articles) -> None:
        """Check actual text, page boundaries, explicit End and the withheld anchor."""
        forbid, words = map(str.split, self.key)
        for pg, row, start in self.evidence:
            p = articles.at(pg)
            if not p.first <= row < p.stop:
                raise ValueError("Incorrect page")
            text = articles.paragraphs(p)[row - p.first].casefold().split()
            expected = [END, *text, END]
            i = start + int(words[0] != END)
            if expected[i : i + len(words)] != words:
                raise ValueError("Incorrect witness")
            if forbid and any(text[j : j + 3] == forbid for j in range(len(text) - 2)):
                raise ValueError("Used the prohibited anchor")


def entries(folder: Path) -> Iterable[Entry]:
    """Join every request with its own list of positions."""
    with (
        (folder / "keys").open(encoding="utf-8") as keys,
        (folder / "places").open(encoding="utf-8") as locations,
    ):
        for a, b in zip(keys, locations, strict=True):
            yield Entry.read(a, b)


def read(folder: Path) -> Cells:
    """Keep up to two placement witnesses on distinct pages."""
    return {e.key: len(e.evidence) for e in entries(folder)}


def verify(folder: Path, step: int = 257) -> None:
    """Sample exact positions in the original training articles."""
    pages = Articles("train")
    total = 0
    for e in islice(entries(folder), 0, None, step):
        e.check(pages)
        total += len(e.evidence)
    print(folder, total, "verified witnesses")
