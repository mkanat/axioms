"""Check proposed positions by a separate scan with the assignments held fixed."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.propose import offers
from ai.training.bridges.sets import STUDY, read
from ai.training.bridges.tables import PG, Books, numbers
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.sets import Pair


class Evidence(NamedTuple):
    """Keep direct and more distant positions distinct."""

    count: int = 0
    two: int = 0
    three: int = 0
    books: int = 0
    first: int = 0
    second: int = 0

    def nearby(self) -> bool:
        """Ask whether either of two other signed distances has a witness."""
        return self.two + self.three > 0


type Records = dict[tuple[str, str, int], Evidence]


def questions() -> set[Pair]:
    """Require every possible recipient, including the original as a check."""
    queries = set()
    for name in STUDY:
        groups = read(name)
        queries.update(
            (x, item.word) for item in offers(name) for x in groups[item.group].words
        )
    return queries


def ids(code: str) -> list[str]:
    """Read the original strings for this pass."""
    root = TATOEBA if code == "a" else PG
    return (root / "index" / "words").read_text(encoding="utf-8").splitlines()


def save(code: str, queries: set[Pair]) -> None:
    """Convert Masses to the corresponding index IDs before making a query."""
    index = {w: i for i, w in enumerate(ids(code))}
    with (OUT / f"{code}.queries").open("w", encoding="utf-8") as out:
        for x, y in sorted(queries):
            if x in index and y in index:
                out.write(f"{index[x]}\t{index[y]}\n")
            elif code != "a":
                raise ValueError("A proposed position is missing from B")


def run(code: str) -> None:
    """Count positions without treating a missing adjacency as a negative judgment."""
    root = TATOEBA if code == "a" else PG
    label = "a" if code == "a" else "b"
    radius = "1" if code == "c" else "3"
    subprocess.run(
        [
            OUT / "probe",
            root / "index" / "text",
            OUT / f"{code}.starts",
            OUT / f"{label}.queries",
            radius,
            OUT / f"{code}.probe",
        ],
        check=True,
    )


def records(code: str) -> Records:
    """Retain the original witness locations for audit."""
    vocabulary = ids(code)
    hits: Records = {}
    with (OUT / f"{code}.probe").open(encoding="utf-8") as stream:
        for line in stream:
            x, y, sign, c, two, three, n, a, b = map(int, line.split())
            hits[(vocabulary[x], vocabulary[y], sign)] = Evidence(
                c, two, three, n, a, b
            )
    return hits


def verify(a: Records, b: Records) -> None:
    """Visit all three assignments and the source for each offered word."""
    for name in STUDY:
        groups = read(name)
        measured: Counter[int] = Counter()
        for item in offers(name):
            for i, x in enumerate(groups[item.group].words):
                k = x, item.word, item.sign
                if a.get(k, Evidence()).count:
                    raise ValueError("Direct evidence in A")
                h = b[k]
                if i == item.donor:
                    if (h.count, h.books, h.first) != (
                        item.count,
                        item.books,
                        item.first,
                    ) or h.books < 2:
                        raise ValueError("Wrong source or book count")
                elif h.count:
                    raise ValueError("Direct evidence in B")
                else:
                    measured[item.sign] += 1
        print(name, "new positions", dict(measured))


def prepare() -> None:
    """Check the assignments in A and B. Access no words of C."""
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_suffix(".cpp"),
            "-o",
            OUT / "probe",
        ],
        check=True,
    )
    books = Books.find(Index(PG / "index"))
    numbers(OUT / "c.starts", books.starts[books.cut :])
    selected = questions()
    for name in ("a", "b"):
        save(name, selected)
        run(name)
    verify(records("a"), records("b"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm", action="store_true")
    if parser.parse_args().confirm:
        run("c")
    else:
        prepare()
