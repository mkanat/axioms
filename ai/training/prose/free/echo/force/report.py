"""Measure the already issued short replies, then check paired identities."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.force.run import NAME, checked
from ai.training.prose.free.echo.natural.gather import markers
from ai.training.prose.run import compile_program, home


def validate(path: Path) -> None:
    """Reject missing or duplicate methods and inconsistent denominators."""
    seen = set()
    totals: dict[tuple[str, ...], tuple[str, ...]] = {}
    with path.open(encoding="ascii") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            spec = tuple(row[k] for k in ("h", "span", "endpoint", "writer", "scope"))
            method = row["rule"]
            if (spec, method) in seen:
                raise ValueError("Repeated response")
            seen.add((spec, method))
            denom = tuple(
                row[k] for k in ("n", "articles", "base", "real", "base_real")
            )
            if totals.setdefault(spec, denom) != denom:
                raise ValueError("Different comparison")
            if method == "free" and int(row["kept_end"]):
                raise ValueError("Unexpected protection")
    if sum(spec[-1] == "all" for spec, _ in seen) != 2 * (4 + 8) * 15:
        raise ValueError("Missing comparison")


def measure(split: str, *, pilot: bool) -> None:
    """Keep author row kinds and overlap data isolated from writing."""
    folder = checked(split, pilot=pilot)
    base = home(pilot=pilot)
    marks = sorted(markers(base, split))
    if len(marks) > 4:
        raise ValueError("Repeated marker spellings")
    marks.extend([0] * (4 - len(marks)))
    scorer = compile_program(NAME + "/score")
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        subprocess.run(
            [scorer, base, split, folder / "trials", stage, *map(str, marks)],
            check=True,
        )
        validate(stage / "counts.tsv")
        files = [(stage / k).replace(folder / k) for k in ("counts.tsv", "same.tsv")]
        stamp([folder / "issued.sha256", *files], stage / "measured.sha256")
        (stage / "measured.sha256").replace(folder / "measured.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    measure(args.split, pilot=args.pilot)
