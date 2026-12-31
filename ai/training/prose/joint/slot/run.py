"""Read a donor's differing position as an origin for a second substitution."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.review import read, same, save, scores
from ai.training.prose.joint.run import WORK, folder, program
from ai.training.prose.run import home


def check(base: Path, split: str, work: Path) -> None:
    """Recount using only the issued replies in the independent common scorer."""
    table = read(work / "all.tsv")
    for method in ("exact", "other"):
        rows = scores(base, split, work / method, whole=False)
        full = next(r for r in rows if r["group"] == "all")
        row = next(
            r
            for r in table
            if r["method"] == method and r["group"] == "one" and r["horizon"] == "1"
        )
        same(full, row, "1", gap=True)
        save(rows, work / f"{method}.checked.tsv")
        rows = scores(base, split, work / method, whole=True)
        full = next(r for r in rows if r["group"] == "all")
        row = next(
            r
            for r in table
            if r["method"] == method and r["group"] == "one" and r["horizon"] == "6"
        )
        same(full, row, "6", gap=True)


def run(step: str, split: str, *, pilot: bool) -> None:
    """Use the original observations and retain only the complete output of each pass."""
    work = WORK / "slot" / ("pilot" if pilot else split)
    work.mkdir(parents=True, exist_ok=True)
    base = home(pilot=pilot)
    gaps = directory(split, pilot=pilot) / "forecasts"
    if step == "check":
        check(base, split, work)
        return
    with TemporaryDirectory(dir=work) as tmp:
        dest = Path(tmp)
        command: list[Path | str] = [program(f"slot/{step}"), base, split]
        if step == "survey":
            with (dest / "survey.tsv").open("w", encoding="utf-8") as f:
                subprocess.run([*command, gaps], check=True, stdout=f)
        elif step == "write":
            subprocess.run([*command, gaps, dest], check=True)
        elif step == "report":
            command.extend([work, folder(pilot=pilot), dest])
            if pilot:
                (dest / "empty").touch()
                command.append(dest / "empty")
            subprocess.run(command, check=True)
        else:
            raise ValueError(step)
        for path in dest.iterdir():
            if path.name != "empty":
                path.replace(work / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("survey", "write", "report", "check"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    run(args.step, args.split, pilot=args.pilot)
