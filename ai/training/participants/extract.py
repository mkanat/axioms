"""Collect pairs of capitalized intervals separated by one to five other Masses."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
OUT = ROOT / "participants"
SOURCES = ("tatoeba", "wiki", "structured", "pg19", "encyclopedia")
NAMES = re.compile(rb"(?<!\S)[A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*(?!\S)")
GAP = re.compile(rb"[a-z]+(?: [a-z]+){0,4}")


class Interval(NamedTuple):
    """Offsets are byte positions within one UTF-8 input row."""

    start: int
    stop: int
    left: bytes
    inside: bytes
    right: bytes

    def show(self) -> bytes:
        """Recover the whole interval, including spaces around the interior."""
        return b" ".join((self.left, self.inside, self.right))


def intervals(text: bytes) -> Iterator[Interval]:
    """Locate maximal, distinct capitalized Collections of at most four words."""
    previous = None
    for current in NAMES.finditer(text):
        if previous and GAP.fullmatch(text, previous.end() + 1, current.start() - 1):
            a, b = previous.group(), current.group()
            if a != b and a.count(b" ") < 4 and b.count(b" ") < 4:
                words = text[previous.end() + 1 : current.start() - 1]
                yield Interval(previous.start(), current.end(), a, words, b)
        previous = current


def save(source: str, part: str = "train") -> None:
    """Store one interval per record, in source order."""
    path = OUT / f"{source}-{part}.tsv"
    OUT.mkdir(exist_ok=True, parents=True)
    counts = [0] * 5
    with (
        (ROOT / source / f"{part}.txt").open("rb") as lines,
        path.with_suffix(".partial").open("wb") as target,
    ):
        for row, text in enumerate(lines):
            for start, stop, a, words, b in intervals(text):
                target.write(
                    b"%d\t%d\t%d\t%s\t%s\t%s\n" % (row, start, stop, a, words, b)
                )
                counts[words.count(b" ")] += 1
    path.with_suffix(".partial").replace(path)
    print(source, part, counts, flush=True)


def read(path: Path) -> Iterator[tuple[int, Interval]]:
    """Recover the numbered row and its ordered positions."""
    with path.open("rb") as stream:
        for line in stream:
            row, start, stop, a, words, b = line.rstrip(b"\n").split(b"\t")
            yield int(row), Interval(int(start), int(stop), a, words, b)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=SOURCES, nargs="+")
    parser.add_argument("--part", choices=["train", "dev", "test"], default="train")
    args = parser.parse_args()
    for name in args.corpus:
        save(name, args.part)
