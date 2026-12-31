"""Score complete passages and distinguish agreement in count, wording and coordinates."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.revisions.locations.construct import records, score
from ai.training.revisions.locations.construct import write as original
from ai.training.revisions.locations.construct.observations import grade
from ai.training.revisions.locations.construct.text import write

if TYPE_CHECKING:
    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.records import Entry

BASE = grade.BASE.parent / "text"
REFERENCES = ("first", "gap", "whole", *write.LOCAL, "train_gap")
PAIRED = tuple(
    f"{metric}_{method}"
    for method in REFERENCES
    for metric in ("different", "gain", "loss")
)
SOURCES = {
    "first": "primary",
    "gap": "all_agree",
    "subset": "subset",
    "train_first": "veto",
    "train_gap": "unanimous",
}
STATISTICS = (
    "rows",
    "exact_first",
    "multiple_paths",
    "multiple_gaps",
    "single_count",
    "single_text",
    "single_text_exact",
    "single_text_multiple_paths",
    "single_text_multiple_gaps",
    "single_text_multiple_gaps_exact",
    "multiple_texts_single_count",
    "ambiguous_intervals",
    "intervals_with_one_text",
    "intervals_with_one_count",
    "intervals_embedded",
    "intervals_with_two_ends_in_agreement",
)


def ambiguity(item: Entry, reply: write.Response, *, correct: bool) -> tuple[int, ...]:
    """Use the first path to score each unique string in a multiple-path comparison."""
    windows = reply.windows
    many = bool(windows)
    gaps = bool(item.answer.ambiguous)
    fixed = len(item.answer.required) == 1
    unique = all(w.text for w in windows)
    if gaps and not many:
        raise ValueError("Multiple insertion choices on a single path")
    if (not gaps and not unique) or (unique and not fixed):
        raise ValueError(
            "Uncertainty about an origin, spelling or count is inconsistent"
        )
    if all(w.count for w in windows) != fixed:
        raise ValueError("Inconsistent overall count")
    return (
        1,
        correct,
        many,
        gaps,
        fixed,
        unique,
        unique and correct,
        unique and many,
        unique and gaps,
        unique and gaps and correct,
        not unique and fixed,
        len(windows),
        *[sum(getattr(w, name) for w in windows) for name in write.LOCAL],
    )


def words(item: Entry, reply: write.Response) -> dict[str, Text]:
    """Check the parent comparisons and all available transfer lengths."""
    choices = reply.choices()
    old = item.answer.choices()
    if choices["gap"] != old["all_agree"] or choices["first"] != old["primary"]:
        raise ValueError("Reference writer changed")
    completed = {a: original.construct(item.y, a) for a in reply.actions}
    for action in reply.actions:
        if len(completed[action]) - len(item.y) not in item.answer.optional:
            raise ValueError("Unsupported insertion count")
    return {name: completed[action] for name, action in choices.items()}


def grade_item(
    case: str,
    item: Entry,
    reply: write.Response,
    results: score.Table,
    paths: score.Table,
) -> None:
    """Count word differences and paired whole-paragraph outcomes by the same labels."""
    texts = words(item, reply)
    good = {name for name, text in texts.items() if text == item.full}
    groups = tuple(score.groups(item))
    support = ambiguity(item, reply, correct="first" in good)
    for sample in groups:
        paths.record((case, sample), support)
    for name, text in texts.items():
        hit = name in good
        paired = tuple(
            value
            for other in REFERENCES
            for value in (
                text != texts[other],
                hit and other not in good,
                not hit and other in good,
            )
        )
        row = (1, hit, text != item.y, len(text) == len(item.full), *paired)
        for sample in groups:
            results.record((case, sample, name), row)


def verify(split: str, results: score.Table) -> None:
    """Reproduce all five references from the independent training evidence study."""
    with (grade.BASE / split / "scores.tsv").open(encoding="ascii") as source:
        earlier = {
            (r["case"], r["sample"], r["method"]): r
            for r in csv.DictReader(source, delimiter="\t")
        }
    for (case, sample, method), values in results.values.items():
        if method in SOURCES:
            match = earlier[(case, sample, SOURCES[method])]
            if [
                int(match[k]) for k in ("pages", "exact", "modified", "right_length")
            ] != values[:4]:
                raise ValueError("Different reference results")


def run(split: str) -> None:
    """Combine already issued actions and scoring addresses in the fixed order."""
    work = BASE / split
    results = score.Table(
        ("case", "sample", "method"),
        ("pages", "exact", "modified", "right_length", *PAIRED),
    )
    paths = score.Table(("case", "sample"), STATISTICS)
    with (work / "outputs").open(encoding="ascii") as stream:
        for case in grade.PRESENTATIONS:
            for item in records.records(split, case):
                grade_item(case, item, write.read(next(stream)), results, paths)
        if next(stream, None):
            raise ValueError("Excess interval answers")
    verify(split, results)
    paths.publish(work / "paths.tsv")
    results.publish(work / "scores.tsv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
