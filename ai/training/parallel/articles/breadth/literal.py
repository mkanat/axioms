"""Run the independent literal controls on every opening where a change is possible."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.parallel.articles.literal.audit import audit
from ai.training.parallel.articles.literal.run import INDICES, predict
from ai.training.parallel.articles.origins import OUT, Prompt

if TYPE_CHECKING:
    from collections.abc import Iterator

DATA = OUT / "breadth"
CUT = 10


def openings(split: str) -> Iterator[Prompt]:
    """Pass only the ten visible tokens and identifiers into the training lookup."""
    previous = -1
    with (DATA / f"{split}.tsv").open(encoding="utf-8") as f:
        for line in f:
            page, number, words = line.rstrip("\n").split("\t")
            prefix = tuple(words.split())
            row = int(number)
            if len(prefix) != CUT or row <= previous:
                raise ValueError("Bad literal request")
            previous = row
            yield Prompt(page, row, prefix, -1, (), ())


def main() -> None:
    """Keep the external enumerator and audit inside the same scratch directory."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", default="dev", choices=["dev", "test"])
    cli.add_argument("--audit", action="store_true")
    args = cli.parse_args()
    action = audit if args.audit else predict
    action(openings(args.split), INDICES, DATA / f"{args.split}.literal.tsv")


if __name__ == "__main__":
    main()
