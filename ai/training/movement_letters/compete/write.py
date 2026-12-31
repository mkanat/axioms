"""Turn statements and questions after deciding between competing letter cuts."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.movement_letters.compete.judge import draw
from ai.training.movement_letters.compete.reconsider import (
    MODES,
    PRIMARY,
    WORK,
    Context,
)
from ai.training.movement_letters.panels import items, project
from ai.training.movement_letters.shorter.propose import NEW as SHORT
from ai.training.movement_letters.shorter.propose import SAMPLES, Writer, requests
from ai.training.movement_letters.write import divide_letters

if TYPE_CHECKING:
    from ai.training.movement_letters.compete.reconsider import Change, Origin
    from ai.training.movement_letters.write import Query
    from ai.training.questions.panel import Item, Words

NEW = "compete"
PANELS = (*SAMPLES, NEW)


def inputs(panel: str) -> dict[str, Item]:
    """Preserve IDs and order across all methods."""
    if panel == NEW:
        return {q.uid: q for q, _, _ in draw()}
    if panel == SHORT:
        return requests(panel)
    return items(panel)


def presentation(old: Words, item: Origin, change: Change) -> Words:
    """If an unchanged U and its tail survived, apply just the extra cut there."""
    tail = item.row[item.offset :]
    if not old or len(change.row) <= len(item.row) or old[-1 - len(tail) : -1] != tail:
        return old
    return (*old[: -1 - len(tail)], *change.row[item.offset :], old[-1])


def rewrite(writer: Writer, q: Query, context: Context) -> dict[str, Words]:
    """Apply a revision only to the input, using the existing counts throughout."""
    origin = context.origin(q.row, q.end)
    old = writer.old.rewrite(q.under(context.nested))
    if origin and origin.kind == "short" and origin.reading:
        old = origin.reading.expand(origin.head, question=True)
    result = dict.fromkeys((*MODES, "output"), old)
    if not origin:
        return result
    for mode in MODES:
        change = context.revise(origin, mode)
        if not change:
            continue
        if change.reading:
            result[mode] = change.reading.expand(change.head, question=True)
        else:
            result[mode] = writer.old.rewrite((*change.row, q.end))
        if mode == PRIMARY:
            result["output"] = presentation(old, origin, change)
    return result


def predict(panel: str, context: Context, writer: Writer) -> None:
    """Isolate letter-only proposals from the control using original word cuts."""
    data = inputs(panel)
    supplied = {uid: project(q.text) for uid, q in data.items()}
    prompts = divide_letters(["".join(w) for w in supplied.values()])
    with (WORK / f"{panel}.tsv").open("w", encoding="ascii") as file:
        output = csv.writer(file, delimiter="\t", lineterminator="\n")
        output.writerow(("uid", "source", *MODES, "output", "given"))
        for uid, q in zip(data, prompts, strict=True):
            answers = rewrite(writer, q, context)
            given = supplied[uid]
            comparison = writer.given.rewrite(given)
            if q.end == ".":
                comparison = (
                    writer.book.answer(given[:-1], "guard", question=True) or comparison
                )
            output.writerow(
                (
                    uid,
                    " ".join((*q.row, q.end)),
                    *(" ".join(w) for w in answers.values()),
                    " ".join(comparison),
                )
            )


def demonstrate(prompts: list[str], context: Context, writer: Writer) -> None:
    """Inspect an opening and the proposed change of ending in one pass."""
    for q in divide_letters(prompts):
        item = context.origin(q.row, q.end)
        changed = context.revise(item, PRIMARY) if item else None
        answer = rewrite(writer, q, context)
        print("Initial", *q.row)
        if item:
            print("Opening", *item.row)
        if changed:
            print("Revised", *changed.row)
        print("Old", *answer["old"])
        print("New", *answer[PRIMARY])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--panels", nargs="+", choices=PANELS)
    group.add_argument("--prompts", nargs="+")
    args = parser.parse_args()
    observations = Context.load()
    initial = Writer()
    if args.prompts:
        demonstrate(args.prompts, observations, initial)
    else:
        for name in args.panels:
            predict(name, observations, initial)
