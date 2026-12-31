"""Score cross-page constraints against fixed proposals on the complete first paragraphs."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.revisions.locations.construct import confirm, records, score, write
from ai.training.revisions.locations.construct.observations import issue
from ai.training.revisions.locations.write import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.locations.construct.records import Entry
    from ai.training.revisions.locations.construct.write import Action

BASE = DEST / "construct" / "observations"
PRESENTATIONS = ("occurrences", "none", "families", "blocks")
REFERENCES = ("primary", "all_agree", "veto", "count")
COLUMNS = tuple(f"{col}_{ref}" for ref in REFERENCES for col in ("gain", "loss"))


def decisions(entry: Entry, plan: dict[str, set[int]]) -> dict[str, Action]:
    """Apply recorded vetoes to a fixed copy of the original span proposals."""
    original = entry.answer.choices()
    first = original["primary"]
    after = {
        key: tuple((g, words) for g, words in first if g not in removed)
        for key, removed in plan.items()
    }
    if any(len(first) - len(after[name]) != len(gaps) for name, gaps in plan.items()):
        raise ValueError("Withdrawal of an ineligible position")
    if not set(after["unanimous"]) <= set(original["all_agree"]):
        raise ValueError("Lost the original agreement restriction")
    after["primary"] = first
    after["all_agree"] = original["all_agree"]
    after["visible"] = ()
    after["subset"] = first if entry.answer.length == len(entry.y) else ()
    return after


def events(evidence: issue.Evidence) -> Iterator[str]:
    """Distinguish containment, directions and uncertain changes."""
    yield "all"
    if evidence.near.n:
        yield "eligible"
    if evidence.near.stay:
        yield "stayed"
    if evidence.near.lost:
        yield "contracted"
    if evidence.near.stay and evidence.near.lost:
        yield "conflict"
    if evidence.near.veto():
        yield "veto"
    if evidence.far.veto():
        yield "wide"
    if evidence.near.expanded:
        yield "opposite"


def exposure(
    table: score.Table, key: str, row: Entry, first: Action, stream: Iterator[str]
) -> None:
    """Count proposal support without choosing among successful histories."""
    targets = dict(row.gaps)
    for (g, words), event in zip(first, issue.histories(first, stream), strict=True):
        width = str(len(words)) if len(words) <= 4 else "longer"
        values = (
            1,
            len(words),
            targets.get(g) == words,
            g not in targets,
            bool(event.earlier),
            bool(event.near.n),
            bool(event.far.n),
        )
        for name in ("all", width):
            for label in events(event):
                table.record((key, name, label), values)


def grade(
    table: score.Table, key: str, item: Entry, choices: dict[str, Action]
) -> None:
    """Score paired whole-text outcomes and the cost of rejecting each span."""
    built = {a: write.construct(item.y, a) for a in set(choices.values())}
    hits = {name for name, action in choices.items() if built[action] == item.full}
    targets = dict(item.gaps)
    groups = tuple(score.groups(item))
    for name, action in choices.items():
        reference = "all_agree" if name == "unanimous" else "primary"
        lost = set(choices[reference]) - set(action)
        yes = name in hits
        changes = tuple(
            result
            for other in REFERENCES
            for result in (yes and other not in hits, not yes and other in hits)
        )
        result = (
            1,
            yes,
            len(built[action]) == len(item.full),
            built[action] != item.y,
            bool(lost),
            len(lost),
            sum(words == targets.get(g) for g, words in lost),
            sum(g in targets and words != targets[g] for g, words in lost),
            sum(g not in targets for g, _ in lost),
            *changes,
        )
        for group in groups:
            table.record((key, group, name), result)


def run(split: str, work: Path) -> None:
    """Join training summaries to the evaluation pages only after output was fixed."""
    performance = score.Table(
        ("case", "sample", "method"),
        (
            "pages",
            "exact",
            "right_length",
            "modified",
            "affected",
            "removed",
            "removed_right",
            "removed_wrong",
            "removed_clean",
            *COLUMNS,
        ),
    )
    support = score.Table(
        ("case", "width", "comparison"),
        ("proposals", "tokens", "right", "clean", "mass", "near", "wide"),
    )
    with (
        (work / "decisions").open(encoding="ascii") as decisions_file,
        (work / "evidence").open(encoding="ascii") as evidence,
    ):
        for key in PRESENTATIONS:
            for row in records.records(split, key):
                choices = decisions(row, issue.read(next(decisions_file)))
                first = choices["primary"]
                exposure(support, key, row, first, evidence)
                choices["count"] = confirm.by_count(row.x, row.y, first)
                grade(performance, key, row, choices)
        if next(evidence, None) or next(decisions_file, None):
            raise ValueError("Unassigned cross-page records")
    performance.publish(work / "scores.tsv")
    support.publish(work / "support.tsv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    run(args.split, BASE / args.split)
