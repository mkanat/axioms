"""Compare occurrence counts with and without an origin on the same literal ties."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.simple.mobility.transfer.run import (
    EDITIONS,
    OUT,
    PARTS,
    compile_tool,
    digest,
)
from ai.training.simple.mobility.transfer.score import verified
from ai.training.simple.mobility.transfer.within import read

if TYPE_CHECKING:
    from pathlib import Path

METHODS = ("literal", "anywhere", "before", "farther", "after", "shorter")
COMPARE = (
    (0, 0),
    (1, 0),
    (2, 0),
    (3, 0),
    (4, 0),
    (5, 0),
    (4, 1),
    (4, 2),
    (4, 3),
    (4, 5),
)


@dataclass
class Count:
    """Record all next-word changes and the balance by page."""

    n: int = 0
    right: int = 0
    changed: int = 0
    gain: int = 0
    loss: int = 0
    article: Counter[int] = field(default_factory=Counter)

    def add(self, i: int, prediction: int, other: int, target: int) -> None:
        """Keep even changed answers for which neither rule was correct."""
        self.n += 1
        self.right += prediction == target
        if prediction != other:
            self.changed += 1
            self.gain += prediction == target
            self.loss += other == target
            self.article[i] += int(prediction == target) - int(other == target)

    def fields(self) -> tuple[int, ...]:
        """Return the row in the same order as the output header."""
        return (
            self.n,
            self.right,
            self.changed,
            self.gain,
            self.loss,
            len(self.article),
            sum(v > 0 for v in self.article.values()),
            sum(v < 0 for v in self.article.values()),
        )


def score(folder: Path) -> None:
    """Compare deterministic decisions after replaying the held-out words."""
    text = array("I")
    text.frombytes((folder / "given").read_bytes())
    starts = [i + 1 for i, w in enumerate(text) if not w]
    entries = {
        (subset, j, k): Count()
        for subset in ("eligible", "no_end", "phrase")
        for j, k in COMPARE
    }
    for pos, width, _n, end, *votes in read(folder / "counts", 10):
        page = bisect_right(starts, pos) - 1
        actual = text[pos + 1]
        for (subset, j, k), tally in entries.items():
            if (subset == "no_end" and end) or (subset == "phrase" and width < 2):
                continue
            tally.add(page, votes[j], votes[k], actual)
    with (folder / "counts.tsv").open("w", encoding="utf-8") as out:
        print(
            "subset\tmethod\tbase\tn\tnext\tchanged\tgain\tloss\tchanged_pages\thelped\thurt",
            file=out,
        )
        for (subset, j, k), tally in entries.items():
            print(subset, METHODS[j], METHODS[k], *tally.fields(), sep="\t", file=out)


def evaluate(program: Path, dest: Path, folder: Path, side: str) -> None:
    """Generate the choices before examining any hidden continuation."""
    verified(folder / "refined.sha256")
    subprocess.run([program, dest, folder, side], check=True)
    digest([folder / "counts"], folder / "counted.sha256")
    score(folder)
    digest([folder / "counts.tsv"], folder / "count_summary.sha256")


def main() -> None:
    """Run the supplementary frequency control on existing tie decisions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PARTS)
    parser.add_argument("--different", action="store_true")
    parser.add_argument("--side", choices=EDITIONS)
    args = parser.parse_args()
    verified(OUT / "train.sha256")
    program = compile_tool(OUT, "counts")
    root = OUT / "different" if args.different else OUT
    for part in args.parts:
        for side in (args.side,) if args.side else EDITIONS:
            evaluate(program, OUT, root / f"{part}.{side}", side)


if __name__ == "__main__":
    main()
