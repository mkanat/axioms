"""Count complete later paragraphs repeated in either training snapshot, after scoring."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.fetch import DEST as LATER
from ai.training.corpus.revisions.pairs import pairs
from ai.training.corpus.revisions.prepare import DEST

if TYPE_CHECKING:
    from collections.abc import Iterable


class Repeat(NamedTuple):
    """Flags name only the earlier partitions in which the later row was also seen."""

    newer: bool
    older: bool
    development: bool

    @property
    def training(self) -> bool:
        """Count the union across the two training inputs."""
        return self.newer or self.older

    def panels(self) -> tuple[str, ...]:
        """Separate each exclusion from the remaining first paragraphs."""
        return (
            "all",
            "train_repeat" if self.training else "no_train_repeat",
            "any_repeat" if any(self) else "no_repeat",
        )


NONE = Repeat(newer=False, older=False, development=False)


def counts(split: str) -> dict[str, int]:
    """Read the independent sizes from the paired corpus metadata."""
    with (DEST / f"{split}.counts.tsv").open(encoding="ascii") as stream:
        return {name: int(n) for name, n in (line.split() for line in stream)}


def read(lines: Iterable[str], bounds: tuple[int, int, int, int]) -> dict[int, Repeat]:
    """Validate all physical row numbers and require the first witnesses in order."""
    last = -1
    table = {}
    for line in lines:
        raw = tuple(map(int, line.split()))
        row, newer, older, dev = raw
        if row <= last or any(
            i < -1 or i >= n for i, n in zip(raw, bounds, strict=True)
        ):
            raise ValueError("Invalid later row or witness")
        last = row
        occurrence = Repeat(newer >= 0, older >= 0, dev >= 0)
        if not any(occurrence):
            raise ValueError("Empty evidence row")
        table[row] = occurrence
    return table


def lookup(split: str) -> dict[int, Repeat]:
    """Use only the existing case-folded lookup and aggregate metadata."""
    here = counts(split)
    training = counts("train")
    bounds = (
        here["paragraphs_2026"],
        training["paragraphs_2026"],
        training["paragraphs_2023"],
        counts("dev")["paragraphs_2026"] if split == "test" else 0,
    )
    with (LATER / f"{split}.repeats.tsv").open(encoding="ascii") as stream:
        return read(stream, bounds)


def run(split: str) -> None:
    """Print the original paragraph counts plus the two distinct exclusion totals."""
    earlier = counts(split)
    repeated = lookup(split)
    print(
        "cohort",
        "sample",
        "n",
        "train_2023",
        "train_2026",
        "both",
        "train",
        "dev",
        "any",
        "no_train",
        "none",
        sep="\t",
    )
    for kind in ("leads", "pairs"):
        observed = {key: [0] * 9 for key in ("all", "same", "changed")}
        for pair in pairs(split, kind):
            row = repeated.get(pair.new_row, NONE)
            values = (
                1,
                row.older,
                row.newer,
                row.older and row.newer,
                row.training,
                row.development,
                any(row),
                not row.training,
                not any(row),
            )
            for key in ("all", "same" if pair.old == pair.new else "changed"):
                for i, value in enumerate(values):
                    observed[key][i] += value
        if (
            observed["all"][0] != earlier[kind]
            or observed["same"][0] != earlier[kind + "_equal"]
        ):
            raise ValueError("Incomplete comparison")
        for key, totals in observed.items():
            print(kind, key, *totals, sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
