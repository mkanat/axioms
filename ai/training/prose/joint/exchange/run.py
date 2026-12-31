"""Compare transferring a single Mass with retaining the donor's own words."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.review import read, same, save, scores
from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home

STAGES = ("write", "prove", "report", "check")


def check(base: Path, split: str, work: Path) -> None:
    """Verify all-cut primary assignments against the shared scorer."""
    table = read(work / "report")
    for mode, h in (("column", "1"), ("whole", "6")):
        report = scores(base, split, work / f"{mode}.replies", whole=h == "6")
        old = next(
            r
            for r in table
            if r["group"] == "fallback"
            and r["method"] == "literal"
            and r["horizon"] == h
        )
        same(next(r for r in report if r["group"] == "all"), old, h, gap=True)
        save(report, work / f"{mode}.checked.tsv")


def run(stage: str, split: str, *, pilot: bool) -> None:
    """Read the pre-existing aligned placements at each request."""
    work = WORK / "exchange" / ("pilot" if pilot else split)
    work.mkdir(exist_ok=True, parents=True)
    base = home(pilot=pilot)
    gap = directory(split, pilot=pilot)
    if stage == "check":
        check(base, split, work)
        return
    with TemporaryDirectory(dir=work) as tmp:
        out = Path(tmp)
        command = program("exchange/" + stage)
        if stage == "write":
            subprocess.run([command, base, split, gap / "forecasts", out], check=True)
        elif stage == "prove":
            subprocess.run([command, base, work, out], check=True)
        elif stage == "report":
            args: list[Path | str] = [command, base, split, work, gap]
            if pilot:
                (out / "empty").touch()
                args.append(out / "empty")
            with (out / "report").open("w", encoding="utf-8") as f:
                subprocess.run(args, stdout=f, check=True)
        else:
            raise ValueError(stage)
        for artifact in out.iterdir():
            if artifact.name != "empty":
                artifact.replace(work / artifact.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*STAGES, "all"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    for step in STAGES if args.stage == "all" else (args.stage,):
        run(step, args.split, pilot=args.pilot)
