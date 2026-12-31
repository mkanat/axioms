"""Prepare the two reading tasks and reproduce the paired results after collection."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from ai.training.prose.free.echo.reading.changes import switches
from ai.training.prose.free.echo.reading.design import design
from ai.training.prose.free.echo.reading.evidence import census
from ai.training.prose.free.echo.reading.measure import report
from ai.training.prose.free.echo.reading.packets import prepare
from ai.training.prose.free.echo.reading.ratings import archive, create, recover, status
from ai.training.prose.run import home

ROOT = home(pilot=False) / "prose" / "free" / "echo" / "reading"
HERE = Path(__file__).parent


def run(mode: str, action: str, *, sources: bool) -> None:
    """Keep pre-reading assignments separate from grades and local text files."""
    folder = ROOT / mode
    if action == "status":
        status(folder)
        return
    pilot = mode == "pilot"
    base = home(pilot=pilot)
    split = "dev" if pilot else mode
    panels = design(base, split, pilot=pilot)
    changes = switches(base / "prose" / "free" / "echo" / split, panels)
    study = prepare(panels, base, split, changes)
    if action == "prepare":
        create(study, folder)
        for panel in study.panels:
            print(panel.name, panel.available, panel.eligible, len(panel.cases))
        print("Packets", sorted(Counter(p.name[0] for p in study.packets).items()))
        for category in (False, True):
            distinct = {v for k, v in study.views.items() if (k[-1] < 0) == category}
            print("Purpose" if category else "Ordinary", len(distinct))
        print("Assignment", study.digest())
        return
    if action == "collect":
        coded = archive(study, folder)
        path = folder / "ratings.tsv"
        if path.exists() and path.read_text(encoding="ascii") != coded:
            raise ValueError("Conflicting ratings archive")
        ratings = recover(study, coded)
        path.write_text(coded, encoding="ascii")
    else:
        coded = (HERE / f"{mode}.tsv").read_text(encoding="ascii")
        ratings = recover(study, coded)
    index = None
    if sources:
        index = census(base / "prose" / "free" / split, ROOT.parent / "natural" / mode)
    report(study, ratings, folder / "tables", index)
    for label, result in zip(("ordinary", "purpose"), ratings, strict=True):
        print(label, len(result.judgments), "displays", len(result.checks), "checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("prepare", "status", "collect", "score"))
    parser.add_argument("--sources", action="store_true")
    args = parser.parse_args()
    if args.sources and args.action in {"prepare", "status"}:
        parser.error("Use --sources only after collecting all grades")
    run(args.mode, args.action, sources=args.sources)
