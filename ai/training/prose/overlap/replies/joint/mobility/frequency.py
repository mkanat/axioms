"""Separate full individual masks and simple training occurrence preferences."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, override

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.collections.report import ACROSS
from ai.training.prose.overlap.replies.joint.mobility.report import (
    REQUEST,
    Experiment,
    alternative,
    joint,
    signed,
    trials,
)
from ai.training.prose.overlap.replies.joint.run import sources

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.replies.exposure import Ledger
    from ai.training.prose.overlap.replies.joint.mobility.report import Trial


def groups(count: int, first: int, second: int, *, full: bool) -> Iterator[str]:
    """Keep both axes independent and a combined saturated check."""
    extent = "saturated" if full else "incomplete"
    common = "issued" if first > second else "rival" if first < second else "equal"
    for label in ("strict", "all") if count == 10 else ("strict",):
        yield label + "_" + extent
        yield label + "_frequent_" + common
        yield label + "_" + extent + "_frequent_" + common


class Control(Experiment):
    """Check a strictly matched decision against the more frequent Mass."""

    def __init__(
        self, methods: list[tuple[Ledger, Path]], folder: Path, counts: memoryview[int]
    ) -> None:
        """Retain exact occurrence offsets from the training postings."""
        super().__init__(methods, folder)
        self.counts = counts
        self.totals: Counter[tuple[str, str]] = Counter()

    def frequency(self, mass: int) -> int:
        """Count all training placements."""
        return self.counts[mass + 1] - self.counts[mass]

    @override
    def add(self, trial: Trial) -> None:
        """Preserve every original candidate and restrict to the strict panel."""
        q = trial.question
        a, b = (signed(table, q.index) for table in self.original[q.method])
        writer = self.names[q.method]
        self.totals[(writer, "first")] += 1
        if a != b:
            return
        self.totals[(writer, "identical")] += 1
        full = all(mask == 1023 for mask in a)
        self.totals[(writer, "saturated")] += full
        if (trial.a ^ trial.b) & ACROSS.first or not trial.a & ACROSS.first:
            return
        x = joint(self.joint, trial.issued, trial.a, a)
        y = joint(self.joint, trial.rival, trial.b, b)
        shared = tuple(i for i, m in enumerate(REQUEST) if x[i] & y[i] & m)
        values = [alternative(shared, x, y, move) for move in range(3)]
        outcome = "issued" if q.own else "rival" if q.other else "neither"
        f, g = self.frequency(trial.issued[5]), self.frequency(trial.rival[5])
        for panel in groups(len(shared), f, g, full=full):
            for condition in ("all", outcome):
                self.rows[(writer, panel, condition)].add(len(shared), values)

    @override
    def show(self) -> None:
        """Include individual mask totals even before applying strict eligibility."""
        columns = ("first", "identical", "saturated")
        print("writer", *columns)
        for method in self.names:
            print(method, *(self.totals[(method, key)] for key in columns))
        super().show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    base = ROOT / "prose"
    directory = base / "overlap" / "replies" / "joint" / args.split
    study = Control(
        sources(base, args.split),
        directory,
        numbers(ROOT / "links" / "index" / "counts"),
    )
    for trial in trials(directory):
        study.add(trial)
    study.show()
