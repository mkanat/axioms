"""Observe arrangements, seal answer ledgers, then count replies independently."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.inquiries.data import ROOT, SPLITS
from ai.training.inquiries.issue import publish
from ai.training.inquiries.respond.live import Reader
from ai.training.inquiries.respond.place import WAYS
from ai.training.inquiries.score import evaluate

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.inquiries.respond.forms import Record

DEST = ROOT / "respond"


def archive(record: Record, path: Path) -> None:
    """Record support and exact example addresses for every recurring form."""
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(
            (
                "arrangement",
                "paragraphs",
                "complete",
                "initial_upper",
                "examples_zero_based",
            )
        )
        for key, s in sorted(record.rules.items(), key=lambda x: (-x[1].count, x[0])):
            out.writerow(
                (
                    key.view(),
                    s.count,
                    s.complete,
                    s.title,
                    " ".join(map(str, s.examples)),
                )
            )


def run(split: str, *, score: bool) -> None:
    """Make the whole set of decisions before opening the evaluation data."""
    folder = DEST / split
    if score:
        compare = tuple(("place", k) for k in (*WAYS, "carry") if k != "place")
        evaluate(folder, split, compare)
        return
    r = Reader()
    folder.mkdir(exist_ok=True, parents=True)
    record = r.inventory.record
    archive(record, folder / "observations.tsv")
    print(record[:5], len(record.rules), flush=True)
    publish(folder, split, r.predict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    run(args.split, score=args.score)
