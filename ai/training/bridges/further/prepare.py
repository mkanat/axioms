"""Prepare the same signed columns at each stopping point without reading E."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.discover import PANELS, WORK, load
from ai.training.bridges.tables import PG, Books, numbers
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.bridges.further.discover import Group

SIZES = (100, 500, 1000)


def groups() -> list[Group]:
    """Include all possible observations before a disjoint draw."""
    return [g for name in PANELS for g in load(f"{name}-all")]


def stops(t: Index, books: Books) -> dict[int, int]:
    """Extend D to whole book boundaries."""
    first = books.starts[books.cut]
    row = t.row(first)
    result = {}
    for target in SIZES:
        end = next(
            j
            for j, p in enumerate(books.starts)
            if p > first and p - first - t.row(p) + row >= target * 1_000_000
        )
        result[target] = end
    return result


def write(
    name: str, path: Path, t: Index, keep: set[str], starts: Sequence[int]
) -> None:
    """Save signed cells, preserving global positions in the source."""
    ids = WORK / f"{name}.centers"
    boundary = WORK / f"{name}.starts"
    numbers(ids, sorted(t.ids[w] for w in keep if w in t.ids))
    numbers(boundary, starts)
    print(
        name,
        "documents",
        len(starts) - 1,
        "positions",
        starts[0],
        starts[-1],
        "tokens",
        starts[-1] - starts[0] - t.row(starts[-1]) + t.row(starts[0]),
        flush=True,
    )
    subprocess.run(
        [
            WORK / "profiles",
            path / "index" / "text",
            ids,
            boundary,
            WORK / f"{name}.cells",
        ],
        check=True,
    )


def run() -> None:
    """Use no confirmation text in the generation of new placements."""
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("profiles.cpp"),
            "-o",
            WORK / "profiles",
        ],
        check=True,
    )
    keep = {w for g in groups() for w in g.words}
    a = Index(TATOEBA / "index")
    write("a", TATOEBA, a, keep, a.starts)
    p = Index(PG / "index")
    books = Books.find(p)
    write("b", PG, p, keep, books.starts[: books.cut + 1])
    for size, end in stops(p, books).items():
        write(f"d{size}", PG, p, keep, books.starts[books.cut : end + 1])
        if size in {SIZES[0], SIZES[-1]}:
            numbers(WORK / f"e{size}.starts", books.starts[end:])


if __name__ == "__main__":
    run()
