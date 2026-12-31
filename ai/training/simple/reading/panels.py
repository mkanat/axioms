"""Prepare the independent reading tasks before accepting any ratings."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.simple.reading import generation, number, packets, relation
from ai.training.simple.reading.corpus import SPLITS

if TYPE_CHECKING:
    from ai.training.simple.reading.packets import Trial

PANELS = {
    "relation": ("visible", "hidden"),
    "writing": ("flow", "grounding"),
    "number": ("number",),
    "balanced": ("balanced",),
}


def offered(part: str, task: str) -> bool:
    """Determine supplementary panels solely from test availability."""
    if part != "reserve":
        return part != "test" or task != "balanced"
    if task == "number":
        return len(number.cohort("test")) < 32
    if task == "relation":
        return len(relation.sample("test")) < 48
    if task == "writing":
        items = generation.sample("test")
        return any(sum(q.selected and q.cut == k for q in items) < 16 for k in (0, 8))
    return task == "balanced"


def numbers(part: str, view: str) -> list[number.Exchange]:
    """Give the challenge the same four cells as the position comparison."""
    if view == "number":
        return number.sample(part)
    if view == "balanced":
        return number.challenge(part, number.cohort(part), per_cell=12)
    raise ValueError(view)


def build(part: str, task: str, *, pilot: bool = False) -> dict[str, list[Trial]]:
    """Use one selection per study, with reader sessions kept separate."""
    views = PANELS[task]
    if task == "relation":
        origins = relation.sample(part)
        return {v: [q.trial(v) for q in origins] for v in views}
    if task == "writing":
        replies = generation.sample(part, pilot=pilot)
        return {v: [q.trial(v) for q in replies] for v in views}
    return {task: [q.trial() for q in numbers(part, task)]}


def main() -> None:
    """Publish packet text locally and public digests for the actual panels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=SPLITS)
    parser.add_argument("tasks", nargs="+", choices=tuple(PANELS))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    part = args.part
    pilot = args.pilot
    if pilot and part not in {"dev", "calibrate"}:
        parser.error("Use the pilot only with dev or calibrate")
    for task in args.tasks:
        if not offered(part, task):
            print("No panel required", part, task)
            continue
        for view, trials in build(part, task, pilot=pilot).items():
            print(part, view, len(trials))
            batches = packets.output(part, view, trials, pilot=pilot)
            packets.availability(trials, batches)


if __name__ == "__main__":
    main()
