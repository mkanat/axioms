"""Use only development coverage and disagreement to select the shared writer."""

from __future__ import annotations

import argparse
from itertools import zip_longest
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.input import output
from ai.training.descriptions.meaning.write.run import share
from ai.training.descriptions.meaning.write.score import text_table

if TYPE_CHECKING:
    from collections.abc import Iterable


class Selection(NamedTuple):
    """No comparison with the published words enters this decision."""

    offered: int
    disagreements: int

    @property
    def ratio(self) -> int:
        """Take the stricter threshold if there are enough cases for the audit."""
        return 32 if self.offered >= 1000 and self.disagreements >= 200 else 128

    @classmethod
    def measure(
        cls,
        records_available: Iterable[bool],
        examined: Iterable[str],
        control: Iterable[str],
    ) -> Selection:
        """Agreement on whether a description exists suffices for the denominator."""
        n = d = 0
        for i, (known, line, raw) in enumerate(
            zip_longest(records_available, examined, control)
        ):
            if line is None or raw is None or known is None:
                raise ValueError("Missing replies")
            a, b = (s.rstrip("\n").split("\t") for s in (line, raw))
            if a[:2] != [str(i), "0"] or a[:3] != b[:3]:
                raise ValueError("Unexpected blank coverage")
            if known and a[2] == "end":
                n += 1
                d += a[-1] != b[-1]
        return cls(n, d)


def determine() -> Selection:
    """Read only the narrower blank development run and reference presence."""
    directory = output(pilot=False) / "dev.blank/32/answers"
    with (
        (DATA / "dev.clean.txt").open(encoding="utf-8") as ref,
        (directory / "main.tsv").open(encoding="utf-8") as left,
        (directory / "raw.tsv").open(encoding="utf-8") as right,
    ):
        return Selection.measure((bool(s.strip()) for s in ref), left, right)


def publish(split: str, mode: str) -> None:
    """Reapply the single choice across both issues without test reference access."""
    decision = output(pilot=False) / "selection.tsv"
    if split == "dev" and mode == "blank":
        selected = determine()
        text_table(
            decision,
            [
                {
                    "paired": selected.offered,
                    "changed": selected.disagreements,
                    "ratio": selected.ratio,
                }
            ],
        )
    (row,) = records(decision)
    chosen = Selection(int(row["paired"]), int(row["changed"]))
    if chosen.ratio != int(row["ratio"]):
        raise ValueError("Selection changed")
    share(split, mode, chosen.ratio, "answers/main", "answers/raw")
    print("Issue", split, mode, "at 1 /", chosen.ratio, "by dev", chosen)


def main() -> None:
    """Publish one pair of streams to the shared audit folder."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("mode", choices=("blank", "prefix"))
    args = parser.parse_args()
    publish(args.split, args.mode)


if __name__ == "__main__":
    main()
