"""Ask for a new occupant with the old Mass and its four visible exterior words."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.positions import DATA, build, locate, windows

if TYPE_CHECKING:
    from pathlib import Path


def numbers(path: Path) -> dict[str, int]:
    """Recover the IDs assigned by the training text."""
    with path.open(encoding="utf-8") as f:
        return {s.rstrip("\n"): i for i, s in enumerate(f)}


def ask(source: Path, training: Path) -> int:
    """Use only qualifying changes and then remove all target fields before writing."""
    center = numbers(training / "centers")
    symbols = numbers(training / "forms")
    n = 0
    with (source / "questions").open("w", encoding="ascii") as out:
        for row in windows(source):
            if row.flags:
                x = center.get(row.x.casefold(), 0)
                exterior = [symbols.get(k.casefold(), 0) for k in row.frames]
                print(x, *exterior, file=out)
                n += 1
    return n


def apply(source: Path, training: Path) -> None:
    """Send the training reader just five integers per question."""
    program = build("write", training)
    with (
        (source / "questions").open("rb") as visible,
        (source / "answers").open("wb") as out,
    ):
        subprocess.run([program, training], stdin=visible, stdout=out, check=True)


def paths(split: str) -> tuple[Path, Path]:
    """Keep the pilot isolated from full observations."""
    if split == "pilot":
        return DATA / "pilot" / "held", DATA / "pilot" / "source"
    return DATA / split, DATA / "train"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test", "pilot"))
    parser.add_argument("step", choices=("prepare", "write"))
    a = parser.parse_args()
    held, trained = paths(a.split)
    if a.step == "prepare":
        if a.split == "test":
            locate(a.split, held)
        print(ask(held, trained), "questions")
    else:
        apply(held, trained)
