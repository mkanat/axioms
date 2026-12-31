"""After scoring, check the same training decisions on pages without complete repeats."""

from __future__ import annotations

import argparse
import csv
from itertools import product
from typing import TYPE_CHECKING

from ai.training.corpus.revisions import overlap
from ai.training.corpus.revisions.prepare import DEST
from ai.training.revisions.locations.construct import records, score, verify
from ai.training.revisions.locations.construct.observations import grade
from ai.training.revisions.locations.construct.text import score as interval
from ai.training.revisions.locations.construct.text import write

if TYPE_CHECKING:
    from ai.training.revisions.locations.construct.records import Entry

PAIRS = (
    ("first", "primary", "veto"),
    ("gap", "all_agree", "unanimous"),
    ("text", "", ""),
)


def differences(item: Entry, reply: write.Response) -> dict[str, tuple[int, ...]]:
    """Read the complete answers by using a second implementation of insertions."""
    choices = reply.choices()
    result: dict[str, tuple[int, ...]] = {}
    for name, _, _ in PAIRS:
        original = verify.render(item.y, choices[name])
        trained = verify.render(item.y, choices[f"train_{name}"])
        first = original == item.full
        final = trained == item.full
        result[name] = (
            1,
            first,
            final,
            original != trained,
            final and not first,
            first and not final,
        )
    return result


def references(split: str, table: score.Table) -> None:
    """Check earlier aggregate results and the counts of both complementary subsets."""
    with (
        (grade.BASE / split / "scores.tsv").open(encoding="ascii") as history,
        (interval.BASE / split / "scores.tsv").open(encoding="ascii") as surfaces,
        (DEST / f"{split}.repeats.tsv").open(encoding="ascii") as corpus,
    ):
        observations = {
            (r["case"], r["sample"], r["method"]): int(r["exact"])
            for r in csv.DictReader(history, delimiter="\t")
        }
        wordings = {
            (r["case"], r["sample"], r["method"]): int(r["exact"])
            for r in csv.DictReader(surfaces, delimiter="\t")
        }
        sizes = {
            r["sample"]: r
            for r in csv.DictReader(corpus, delimiter="\t")
            if r["cohort"] == "leads"
        }
    for (case, sample, panel, name), values in table.values.items():
        if sample in sizes and panel in {"all", "no_train_repeat", "no_repeat"}:
            key = {"all": "n", "no_train_repeat": "no_train", "no_repeat": "none"}[
                panel
            ]
            if values[0] != int(sizes[sample][key]):
                raise ValueError("Different paragraph count")
        if panel == "all":
            verify_totals(table, (case, sample, name), values, observations, wordings)


def verify_totals(
    table: score.Table,
    key: tuple[str, str, str],
    expected: list[int],
    observations: dict[tuple[str, str, str], int],
    wordings: dict[tuple[str, str, str], int],
) -> None:
    """Reassemble each split with zero counts when one side has no observations."""
    case, sample, name = key
    sources = {writer: (left, right) for writer, left, right in PAIRS}
    before, after = sources[name]
    claimed = wordings[key], wordings[(case, sample, f"train_{name}")]
    if before and claimed != (
        observations[(case, sample, before)],
        observations[(case, sample, after)],
    ):
        raise ValueError("Differences between the two original evaluations")
    if tuple(expected[1:3]) != claimed:
        raise ValueError("Different exact counts after recombination")
    for match, rest in (
        ("train_repeat", "no_train_repeat"),
        ("any_repeat", "no_repeat"),
    ):
        empty = [0] * len(expected)
        a = table.values.get((case, sample, match, name), empty)
        b = table.values.get((case, sample, rest, name), empty)
        if [u + v for u, v in zip(a, b, strict=True)] != expected:
            raise ValueError("Overlapping or omitted records")


def run(split: str) -> None:
    """Apply repeat labels after all forecasts have been filed and scored."""
    repeated = overlap.lookup(split)
    totals = score.Table(
        ("case", "sample", "panel", "method"),
        ("pages", "before", "after", "different", "gain", "loss"),
    )
    with (interval.BASE / split / "outputs").open(encoding="ascii") as answers:
        for case in grade.PRESENTATIONS:
            for item in records.records(split, case):
                row = repeated.get(item.address.new, overlap.NONE)
                changes = differences(item, write.read(next(answers)))
                for sample in score.groups(item):
                    if sample not in {"all", "changed", "both_wrong"}:
                        continue
                    for panel, (name, values) in product(row.panels(), changes.items()):
                        totals.record((case, sample, panel, name), values)
        if next(answers, None):
            raise ValueError("Trailing decisions")
    references(split, totals)
    totals.publish(grade.BASE / split / "overlap.tsv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
