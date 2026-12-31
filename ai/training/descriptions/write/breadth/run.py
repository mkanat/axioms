"""Measure changes of origin and paired breadth controls."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.descriptions.write.channel import Trial, issue
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.run import CHECKS, digest
from ai.training.descriptions.write.score import measure, write

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.write.score import Panel


def score(base: Path, trial: Trial, *, pilot: bool = False) -> Panel:
    """Cross-check prior decisions and compute ordinary paired comparisons."""
    folder = base / "breadth"
    split, mode = trial
    controls = {"shared": "shared", "wider": "wider", "repeated": "repeated"}
    if mode == "blank":
        controls["unaltered"] = "shared_wider"
    for new, old in controls.items():
        source = base / f"{split}.{old}.{mode}.tsv"
        copy = folder / f"{split}.{new}.{mode}.tsv"
        if digest(source) != digest(copy):
            raise ValueError(f"Prior control changed for {new}")
    panel = measure(folder, split, mode, pilot=pilot)
    write(folder / f"{split}.{mode}.scores.tsv", panel)
    return panel


def order(panel: Panel) -> list[tuple[int, int, str]]:
    """Select only on paired articles. Break ties by first Mass, then name."""
    return sorted(
        (
            (v.exact, v.first, rule)
            for (group, rule), v in panel.items()
            if group == "pairs"
        ),
        key=lambda row: (-row[0], -row[1], row[2]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("issue", "score"))
    parser.add_argument("mode", choices=("blank", "prefix"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for the rehearsal")
    directory = root(pilot=args.pilot)
    current = Trial(args.split, args.mode)
    if args.action == "issue":
        source = CHECKS / "pilot" if args.pilot else CHECKS
        issue(
            directory,
            source / f"{args.split}.{args.mode}.tsv",
            directory / "breadth",
            current,
            area="breadth",
        )
    else:
        results = score(directory, current, pilot=args.pilot)
        for count, first, name in order(results):
            print(name, first, count)
