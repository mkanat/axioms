"""Prepare, issue and check the whole-paragraph intervention independently."""

from __future__ import annotations

import argparse

from ai.training.revisions.movement.documents.anchors import catalog
from ai.training.revisions.movement.documents.check import check
from ai.training.revisions.movement.documents.issue import issue
from ai.training.revisions.movement.documents.project import expose, train
from ai.training.revisions.movement.run import Experiment


def run(trial: Experiment, step: str) -> None:
    """Use the same matched set as the internal-movement study."""
    d = trial.directory
    d.mkdir(parents=True, exist_ok=True)
    f = d / "train.marks"
    changes = d / "train.turns"
    anchor = d / "train.anchors"
    visible = d / f"{trial.split}.marks"
    if step in {"train", "pilot"}:
        train(trial.paired("train"), f, changes)
    if step in {"train", "count", "pilot"}:
        catalog(f, changes, anchor)
    if step in {"expose", "pilot"}:
        expose(trial.paired(trial.split), visible)
    if step in {"issue", "pilot"}:
        issue(visible, anchor, d / f"{trial.split}.order")
    if step in {"check", "pilot"}:
        check(trial)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "step", choices=("train", "count", "expose", "issue", "check", "pilot")
    )
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    if args.step == "pilot" and args.split == "test":
        parser.error("The pilot is development only")
    run(Experiment("pairs", args.split, args.step == "pilot"), args.step)
