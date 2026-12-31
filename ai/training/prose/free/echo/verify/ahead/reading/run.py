"""Prepare separately assigned displays, then collect and reproduce blind grades."""

from __future__ import annotations

import argparse
from pathlib import Path

from ai.training.prose.free.echo.reading import ratings
from ai.training.prose.free.echo.verify.ahead.reading.measure import Grades, report
from ai.training.prose.free.echo.verify.ahead.reading.sample import folder, setup

HERE = Path(__file__).parent


def run(part: str, action: str) -> None:
    """Keep grades closed during assignment."""
    work = folder(part)
    if action == "status":
        ratings.status(work)
        return
    s = setup(part)
    if action == "prepare":
        ratings.create(s.fresh, work)
        stamp = work / "sources.tsv"
        if stamp.exists() and stamp.read_text(encoding="ascii") != s.hashes():
            raise ValueError("Changed sources")
        stamp.write_text(s.hashes(), encoding="ascii")
        for panel in s.selected.panels:
            print(panel.name, panel.available, panel.distinct, panel.eligible)
        print(
            "views",
            len(set(s.selected.views.values())),
            "assigned",
            len(set(s.fresh.views.values())),
        )
        print("packets", len(s.fresh.packets), s.fresh.digest())
        return
    if action == "collect":
        if (work / "sources.tsv").read_text(encoding="ascii") != s.hashes():
            raise ValueError("Different assignment")
        text = ratings.archive(s.fresh, work)
        dest = work / "ratings.tsv"
        if dest.exists() and dest.read_text(encoding="ascii") != text:
            raise ValueError("Different ratings")
        dest.write_text(text, encoding="ascii")
        print(dest)
        return
    signatures = (HERE / part / "sources.tsv").read_text(encoding="ascii")
    if signatures != s.hashes():
        raise ValueError("Changed sources")
    old = (HERE.parents[2] / "reading" / f"{part}.tsv").read_text(encoding="ascii")
    fresh = (HERE / part / "ratings.tsv").read_text(encoding="ascii")
    grades = Grades(
        ratings.recover(s.previous, old).main, ratings.recover(s.fresh, fresh).main
    )
    report(s, grades).save(work / "tables")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("prepare", "status", "collect", "score"))
    args = parser.parse_args()
    run(args.part, args.action)
