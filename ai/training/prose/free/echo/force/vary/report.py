"""Compare the competing endings after sealing all choices."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.force.run import NAME, checked, verify
from ai.training.prose.free.echo.natural.gather import markers
from ai.training.prose.run import compile_program, home

TABLES = ("counts", "contrasts", "interval", "cases")


def read(path: Path) -> list[dict[str, str]]:
    """Load one compact summary."""
    with path.open(encoding="ascii") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def validate(folder: Path, stage: Path) -> None:
    """Match ordinary and exact totals from the independently issued parent trials."""
    parent = {
        (r["h"], r["endpoint"]): r
        for r in read(folder / "counts.tsv")
        if r["span"] == "apart"
        and r["writer"] == "combined"
        and r["rule"] == "exact"
        and r["scope"] == "all"
    }
    rows = {}
    for row in read(stage / "counts.tsv"):
        if row["scope"] != "all":
            continue
        h, end = row["h"], row["endpoint"]
        other = parent[(h, end)]
        for k in ("n", "articles", "base", "real", "base_real"):
            if row[k] != other[k]:
                raise ValueError(("Inconsistent ordinary answer", h, end, k))
        key = (h, end, row["positions"], row["gate"])
        if key in rows:
            raise ValueError(key)
        rows[key] = row
    if len(rows) != 150:
        raise ValueError("Missing intervention")
    for r in read(stage / "contrasts.tsv"):
        if r["scope"] != "all":
            continue
        h, end, g = r["h"], r["endpoint"], r["gate"]
        target = rows[(h, end, r["positions"], g)]["trial"]
        old = (
            parent[(h, end)]["trial"]
            if r["other"] == "exact"
            else rows[(h, end, r["other"], g)]["trial"]
        )
        if (r["base"], r["trial"]) != (old, target):
            raise ValueError("Different paired comparison")


def measure(split: str, *, pilot: bool) -> None:
    """Open the reference only after validating the sealed ballots."""
    folder = checked(split, pilot=pilot)
    target = folder / "vary"
    verify(target, "issued", ("packed.sha256", "choices"))
    base = home(pilot=pilot)
    marks = sorted(markers(base, split))
    marks.extend([0] * (4 - len(marks)))
    scorer = compile_program(NAME + "/vary/score")
    with TemporaryDirectory(dir=target) as temp:
        stage = Path(temp)
        subprocess.run(
            [scorer, base, split, target / "choices", stage, *map(str, marks)],
            check=True,
        )
        validate(folder, stage)
        files = [(stage / f"{k}.tsv").replace(target / f"{k}.tsv") for k in TABLES]
        stamp([target / "issued.sha256", *files], stage / "measured.sha256")
        (stage / "measured.sha256").replace(target / "measured.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    measure(args.split, pilot=args.pilot)
