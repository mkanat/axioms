"""Discover and match marker strings without ever constructing variable words."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from itertools import islice
from typing import TYPE_CHECKING

from ai.training.boundaries.run import STRIDE, Boundary, Positions
from ai.training.unspaced_titles.run import OUT, letters_only
from ai.training.wordspaces.stream import BASE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

RAW = BASE / "structured"


def pieces(source: Path, width: int) -> Iterator[list[str]]:
    """Take five consecutive equal-width Collections from Start."""
    with source.open("rb") as rows:
        for line in islice(rows, 0, None, STRIDE):
            prefix = line[: 5 * width].decode("ascii").strip().lower()
            if prefix:
                yield [prefix[i : i + width] for i in range(0, len(prefix), width)]


def learn(path: Path) -> dict[str, Boundary]:
    """Reuse Start+2 through +4 with uniform two-, three- or four-letter units."""
    rules: dict[str, Boundary] = {}
    for width in (2, 3, 4):
        table = Positions.observe(pieces(path, width))
        for n in (4, 8):
            rule = Boundary.from_table(table, n)
            key = f"chunk{width}x{n}"
            rules[key] = rule
            print(key, rule.opener, sorted(rule.markers), flush=True)
    return rules


def freeze(path: Path, rules: dict[str, Boundary], output: Path) -> None:
    """Look for each discovered string at any distance from Start."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with path.open(encoding="ascii") as rows, output.open("w", encoding="ascii") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(("row", *rules))
        for i, line in enumerate(rows):
            letters = line.strip().lower()
            if letters and not letters.isalpha():
                raise ValueError("Nonletters in raw stream")
            guesses = [
                letters_only(letters, r.opener, r.markers) for r in rules.values()
            ]
            writer.writerow((i, *guesses))
    print(output, sha256(output.read_bytes()).hexdigest())


def main() -> None:
    """Freeze the direct letter-only controls independently."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("dev", "test"))
    args = parser.parse_args()
    rules = learn(RAW / "train.letters")
    for split in args.splits:
        freeze(RAW / f"{split}.letters", rules, OUT / f"{split}.bare.tsv")


if __name__ == "__main__":
    main()
