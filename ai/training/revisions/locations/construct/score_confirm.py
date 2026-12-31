"""Compare the saved return checks on matched questions and entire pages."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.revisions.locations.construct import (
    confirm,
    prepare,
    records,
    score,
    write,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.records import Entry
    from ai.training.revisions.locations.construct.write import Action

REFERENCES = ("primary", "one_check", "count", "stable", "subset")
COLUMNS = tuple(f"{name}_{ref}" for ref in REFERENCES for name in ("gain", "loss"))
OLD = ("visible", "subset", "all_agree", "primary", "both")
METHODS = (*OLD, *confirm.METHODS)


def read(split: str, case: str) -> Iterator[tuple[Entry, dict[str, Action]]]:
    """Associate responses with private addresses only after the return check."""
    work = prepare.base(split, case)
    with (work / "confirmations").open(encoding="ascii") as file:
        for row, output in zip(records.records(split, case), file, strict=True):
            choices = confirm.read(output)
            before = row.answer.choices()
            choices.update({k: before[k] for k in ("primary", "both", "all_agree")})
            choices["visible"] = ()
            choices["subset"] = (
                choices["primary"] if row.answer.length == len(row.y) else ()
            )
            if (
                not set(choices["stable"])
                <= set(choices["one_check"])
                <= set(choices["primary"])
            ):
                raise ValueError("A withdrawn proposal reappeared")
            if choices["primary"] == choices["one_check"] != choices["stable"]:
                raise ValueError("Mutation after apparent stability")
            if (
                row.answer.length == len(row.y)
                and choices["stable"] != choices["primary"]
            ):
                raise ValueError("A copy failed the return check")
            yield row, choices


def labels(row: Entry) -> tuple[str, ...]:
    """Distinguish the case where position alone permits copying the earlier input."""
    result = list(score.groups(row))
    if row.answer.length == len(row.y):
        result.append("embedded")
        if row.x != row.full:
            result.append("embedded_other")
            if row.y == row.full:
                result.append("deletion")
    else:
        result.append("not_embedded")
    return tuple(result)


def outputs(row: Entry, options: dict[str, Action]) -> dict[str, Text]:
    """Write complete passages from the recorded interval choices."""
    built = {a: write.construct(row.y, a) for a in set(options.values())}
    return {k: built[v] for k, v in options.items()}


class Results:
    """Keep comparisons paired even where two writers modify different positions."""

    def __init__(self) -> None:
        """Name the measures for publication."""
        keys = ("sample", "method")
        self.scores = score.Table(
            keys,
            (
                "n",
                "exact",
                "right_length",
                "modified",
                "different_once",
                "offered_spans",
                "exact_spans",
                "wrong_insertions",
                *COLUMNS,
            ),
        )
        self.pages = score.Table(keys, ("pages", "all_exact", *COLUMNS))

    def question(
        self, row: Entry, choices: dict[str, Action], sections: tuple[str, ...]
    ) -> set[str]:
        """Grade a complete paragraph, its length and its transfers separately."""
        texts = outputs(row, choices)
        correct = {k for k, v in texts.items() if v == row.full}
        targets = dict(row.gaps)
        for method, text in texts.items():
            yes = method in correct
            changes = tuple(
                value
                for ref in REFERENCES
                for value in (yes and ref not in correct, not yes and ref in correct)
            )
            action = choices[method]
            counts = (
                1,
                yes,
                len(text) == len(row.full),
                text != row.y,
                text != texts["one_check"],
                len(action),
                sum(words == targets.get(gap) for gap, words in action),
                sum(gap not in targets for gap, _ in action),
                *changes,
            )
            for section in sections:
                self.scores.record((section, method), counts)
        return correct

    def page(self, batch: Iterator[tuple[Entry, dict[str, Action]]]) -> None:
        """Count wins after aggregating all positions of one article."""
        by_page: dict[str, Counter[str]] = defaultdict(Counter)
        totals: Counter[str] = Counter()
        for item, choices in batch:
            sections = labels(item)
            correct = self.question(item, choices, sections)
            for key in sections:
                by_page[key].update(correct)
                totals[key] += 1
        for label, hits in by_page.items():
            for method in METHODS:
                exact = hits[method]
                changes = tuple(
                    value
                    for ref in REFERENCES
                    for value in (exact > hits[ref], exact < hits[ref])
                )
                self.pages.record(
                    (label, method), (1, exact == totals[label], *changes)
                )

    def publish(self, work: Path) -> None:
        """Keep baseline figures in the comparison files too."""
        self.scores.publish(work / "confirm-scores.tsv")
        self.pages.publish(work / "confirm-pages.tsv")


def run(split: str, case: str) -> None:
    """Read a completed trial before writing scores."""
    tables = Results()
    for _, batch in groupby(
        read(split, case), key=lambda record: record[0].address.page
    ):
        tables.page(batch)
    tables.publish(prepare.base(split, case))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    parser.add_argument("case", choices=prepare.CASES)
    args = parser.parse_args()
    run(args.split, args.case)
