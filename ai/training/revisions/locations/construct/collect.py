"""Collect all five presentation tables and digests of the larger local records."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.revisions.prepare import digest
from ai.training.revisions.locations.construct.prepare import CASES, base

if TYPE_CHECKING:
    from pathlib import Path

SMALL = (
    "scores.tsv",
    "pages.tsv",
    "gaps.tsv",
    "support.tsv",
    "confirm-scores.tsv",
    "confirm-pages.tsv",
    "verified.tsv",
)
LARGE = ("requests", "key", "answers", "confirmations")


def merge(split: str, path: Path) -> None:
    """Keep the presentation name separate from the scoring subsets."""
    with path.open("w", encoding="ascii") as out:
        header = ""
        for case in CASES:
            with (base(split, case) / path.name).open(encoding="ascii") as rows:
                first = next(rows)
                if not header:
                    header = first
                    out.write("case\t" + header)
                if header != first:
                    raise ValueError("Incompatible summary fields")
                for row in rows:
                    out.write(case + "\t" + row)


def collect(split: str) -> None:
    """Write small aggregate files under the same private partition directory."""
    folder = base(split, CASES[0]).parent
    for name in SMALL:
        merge(split, folder / name)
    with (folder / "local.sha256").open("w", encoding="ascii") as out:
        for case in CASES:
            for item in LARGE:
                path = base(split, case) / item
                print(digest(path), path, sep="  ", file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    args = parser.parse_args()
    collect(args.split)
