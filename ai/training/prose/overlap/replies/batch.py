"""Replay the frozen exposure procedure, including two secondary ledgers."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import Records
from ai.training.prose.overlap.replies import stream
from ai.training.prose.overlap.replies.exposure import Ledger
from ai.training.prose.overlap.replies.report import audit, report
from ai.training.prose.overlap.replies.run import ledger, run

if TYPE_CHECKING:
    from pathlib import Path


def inputs(base: Path, split: str) -> list[Ledger]:
    """Use the corresponding fallbacks for returns, opening and article history."""
    return [
        ledger(base, split, name, "one_column")
        for name in ("returns", "columns", "history", "opening")
    ] + [
        Ledger("sixchange", base / "history" / (split + ".sixchange"), "one_whole"),
        Ledger("opening_column", base / "opening" / (split + ".column"), "one_column"),
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "audit", "report", "pieces"))
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    sources = inputs(ROOT / "prose", args.split)
    dest = (
        ROOT
        / "prose"
        / "overlap"
        / "replies"
        / args.split
        / "-".join(s.name for s in sources)
    )
    if args.action == "run":
        run(Records(ROOT, args.split), sources, dest)
    elif args.action == "audit":
        audit(ROOT, sources, dest, pilot=False)
    elif args.action == "pieces":
        stream.report(Records(ROOT, args.split), sources, dest)
    else:
        report(sources, dest)
