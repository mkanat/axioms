"""Score frozen proposals with correct and crossed references."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import PANEL as EARLIER
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.study import FRESH, questions
from ai.training.subjects.study import METHODS, OUT, PANEL

if TYPE_CHECKING:
    from ai.training.definitions.study import Trial

type Response = dict[str, str]


def dev() -> list[Trial]:
    """Combine the three earlier panels for development comparisons only."""
    return [
        t
        for path in (EARLIER, EARLIER.with_name("replication.tsv"), FRESH)
        for t in questions(path)
    ]


def comparisons(panel: str) -> list[Trial]:
    """Check the designed pairs without consulting the proposals."""
    if panel == "dev":
        return dev()
    items = list(questions(PANEL / f"{panel}.tsv"))
    for a, b in zip(items[::2], items[1::2], strict=True):
        if (
            a.group != b.group
            or a.expected == b.expected
            or tokenize(a.prompt).split()[-3:] != tokenize(b.prompt).split()[-3:]
        ):
            raise ValueError(f"Mismatched prompts in {panel}")
    return items


def hit(row: Response, name: str, label: str) -> bool:
    """Permit additional tokens for the free continuation only."""
    if name == "free":
        return (row[name] + " ").startswith(label + " ")
    return row[name] == label


def totals(
    items: list[Trial], rows: list[Response], name: str, *, paired: bool
) -> Counter[str]:
    """Count the same outputs against both answers, retaining every failure."""
    score: Counter[str] = Counter()
    for i, (item, row) in enumerate(zip(items, rows, strict=True)):
        if row["prompt"] != item.prompt or int(row["i"]) != i + 1:
            raise ValueError("Changed question")
        correct = hit(row, name, item.expected)
        score["n"] += 1
        score["hit"] += correct
        score["gain"] += correct and not hit(row, "combined", item.expected)
        score["loss"] += not correct and hit(row, "combined", item.expected)
        if paired:
            score["crossed"] += hit(row, name, items[i ^ 1].expected)
            if i % 2 == 1:
                score["both"] += correct and hit(
                    rows[i - 1], name, items[i - 1].expected
                )
                score["same"] += row[name] == rows[i - 1][name]
        if name == "primary":
            score[item.group] += correct
            for flag in ("switch", "changed", "complete", "last3", "local"):
                score[flag] += int(row[flag])
                score[flag + "_correct"] += correct and row[flag] == "1"
    return score


def report(source: str, panel: str, *, blind: bool) -> None:
    """Compare every registered method to the description-to-title rule."""
    tag = "-blind" if blind else ""
    path = OUT / f"{source}-{panel}{tag}.tsv"
    print(source, panel, sha256(path.read_bytes()).hexdigest())
    with path.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
    items = comparisons(panel)
    for name in METHODS:
        print(name, dict(totals(items, rows, name, paired=panel != "dev")))


def main() -> None:
    """Evaluate both snapshots separately on the same questions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    args = parser.parse_args()
    earlier = {t.expected for t in dev()}
    previous = {t.prompt.casefold() for t in dev()}
    for panel in ("atlas", "plain"):
        items = comparisons(panel)
        print(
            panel,
            "seen prompts",
            sum(t.prompt.casefold() in previous for t in items),
            "seen answers",
            sum(t.expected in earlier for t in items),
        )
        for source in ("structured", "encyclopedia"):
            report(source, panel, blind=args.blind)
    if not args.blind:
        for source in ("structured", "encyclopedia"):
            report(source, "dev", blind=False)


if __name__ == "__main__":
    main()
