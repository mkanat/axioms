"""Prepare the neighbors of an observed origin and verify a sample against the text."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.initials.discover import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator

MARK = "("
END = ")"


class Example(NamedTuple):
    """One observed punctuation origin, with input and subsequent positions."""

    row: int
    column: int
    prior: tuple[str, ...]
    later: tuple[str, ...]

    def answer(self) -> str:
        """Check the form, leaving the actual relationship open."""
        if len(self.later) >= 2 and self.later[1] == END:
            a = self.later[0]
            if 2 <= len(a) <= 7 and a.isascii() and a.isalpha() and a.isupper():
                return a
        return ""


def examples(split: str) -> Iterator[Example]:
    """Read a lossless sequence of local positions including paragraph ends."""
    with (WORK / f"{split}.windows").open(encoding="utf-8") as f:
        for line in f:
            row, col, left, right = line.rstrip("\n").split("\t")
            yield Example(int(row), int(col), tuple(left.split()), tuple(right.split()))


def build() -> Path:
    """Compile the literal scan of the training paragraphs."""
    WORK.mkdir(exist_ok=True, parents=True)
    exe = WORK / "scan"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_suffix(".cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def check(split: str) -> None:
    """Verify the saved locations and their directions in the original articles."""
    source = Articles(split)
    actual = 0
    with (WORK / f"{split}.windows").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i % 17309:
                continue
            r, c, left, right = line.rstrip("\n").split("\t")
            row = int(r)
            j = int(c)
            page = source.by_row(row)
            tokens = source.paragraphs(page)[row - page.first].split()
            if (
                tokens[j] != MARK
                or tokens[max(j - 12, 0) : j] != left.split()
                or tokens[j + 1 : j + 7] != right.split()
            ):
                raise ValueError("Incorrect projection")
            actual += 1
    print(split, actual, "verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", nargs="+", choices=["train", "dev", "test"])
    exe = build()
    for part in parser.parse_args().split:
        subprocess.run([exe, DEST / f"{part}.txt", WORK / part, MARK], check=True)
        check(part)
