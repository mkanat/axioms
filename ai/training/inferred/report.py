"""Compare frozen open continuations on the original panels with every failure."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.definitions.study import FRESH, questions
from ai.training.inferred.collisions import RUNS
from ai.training.inferred.predict import PANELS
from ai.training.inferred.prepare import OUT
from ai.training.subjects.report import comparisons, totals

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.definitions.study import Trial
    from ai.training.subjects.report import Response


class Panel(NamedTuple):
    """Keep Fresh separate although Subjects used it for development."""

    name: str
    trials: list[Trial]
    rows: list[Response]


def panels(cut: str) -> Iterator[Panel]:
    """Check row identities and split off the Definitions test questions."""
    for name in PANELS:
        trials = comparisons(name)
        with (OUT / cut / f"{name}.tsv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
        totals(trials, rows, "primary", paired=name != "dev")
        if name == "dev":
            fresh = list(questions(FRESH))
            split = len(trials) - len(fresh)
            if trials[split:] != fresh:
                raise ValueError("Changed development set")
            yield Panel(name, trials[:split], rows[:split])
            for i, row in enumerate(rows[split:], 1):
                row["i"] = str(i)
            yield Panel("fresh", fresh, rows[split:])
        else:
            yield Panel(name, trials, rows)


def report(cut: str) -> None:
    """Use the original full-answer and crossed-reference checks."""
    for panel, trials, rows in panels(cut):
        for method in ("combined", "primary", "free"):
            score = totals(trials, rows, method, paired=panel != "dev")
            print(
                cut,
                panel,
                method,
                *(
                    score[key]
                    for key in (
                        "n",
                        "hit",
                        "crossed",
                        "both",
                        "gain",
                        "loss",
                        "switch",
                        "switch_correct",
                    )
                ),
                sep="\t",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cuts", nargs="+", choices=RUNS)
    print("titles panel method n hit crossed both gain loss switch switched_hits")
    for choice in parser.parse_args().cuts:
        report(choice)
