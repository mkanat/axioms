"""Collect signed interval witnesses and exact terminal Collections in B."""

from __future__ import annotations

import subprocess
from array import array
from pathlib import Path

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import ROOT, Index

PG = ROOT / "pg19"
WORK = ROOT / "interval_end"


def books() -> list[tuple[str, str, int, int, str]]:
    """Read split, identity, number of paragraphs, tokens and checksum."""
    path = PG / "books.tsv"
    return [
        (a, b, int(c), int(d), e)
        for a, b, c, d, e in (
            s.split() for s in path.read_text(encoding="utf-8").splitlines()[1:]
        )
    ]


def training() -> list[tuple[str, int]]:
    """Confirm that the prediction corpus ends at a book boundary."""
    out = []
    start = 2
    for split, name, rows, tokens, _ in books():
        if split != "train":
            continue
        out.append((name, start))
        start += tokens + rows
        if start * 4 >= (HERE / "text").stat().st_size:
            break
    if start * 4 != (HERE / "text").stat().st_size:
        raise ValueError("Partial book")
    return out


def collect(index: Path, out: Path, starts: list[int]) -> None:
    """Pass document breaks and the set of letter-only Masses to the counter."""
    table = Index(index)
    out.mkdir(exist_ok=True, parents=True)
    with (out / "starts").open("wb") as stream:
        array("I", [*starts, len(table.text)]).tofile(stream)
    with (out / "letters").open("wb") as stream:
        array("I", (i for i, w in enumerate(table.words) if w.isalpha())).tofile(stream)
    exe = out / "collect"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Werror",
            "-Wextra",
            "-O3",
            Path(__file__).with_suffix(".cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    subprocess.run([exe, index, out], check=True)


if __name__ == "__main__":
    collect(HERE, WORK, [start for _, start in training()])
