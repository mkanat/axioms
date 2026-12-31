"""Check archived changes against author choices in separate held-out articles."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.review import read
from ai.training.prose.joint.run import WORK, folder, program
from ai.training.prose.run import home

if TYPE_CHECKING:
    from ai.training.prose.joint.review import Record


def verify(data: list[Record], counts: list[Record]) -> None:
    """Reconcile all full openings and first changes with the earlier score pass."""
    for h in ("1", "6"):
        for new, old in (("all", "change"), ("first_change", "first_change")):
            (summary,) = (
                r
                for r in data
                if r["view"] == "whole"
                and r["horizon"] == h
                and r["comparison"] == "author"
                and r["scope"] == "all"
                and r["group"] == new
            )
            (earlier,) = (
                r
                for r in counts
                if r["horizon"] == h and r["group"] == old and r["method"] == "combined"
            )
            for k in ("n", "pages", "before", "after", "gain", "loss", "up", "down"):
                if summary[k] != earlier[k]:
                    raise ValueError((k, summary, earlier))


def run(split: str, *, pilot: bool) -> None:
    """Read the combined ledgers with no option to change the writer."""
    work = WORK / "alternatives" / ("pilot" if pilot else split)
    work.mkdir(parents=True, exist_ok=True)
    ledgers = folder(pilot=pilot)
    with TemporaryDirectory(dir=work) as tmp:
        out = Path(tmp)
        command: list[Path | str] = [
            program("alternatives/record"),
            home(pilot=pilot),
            split,
            ledgers,
            out,
        ]
        if pilot:
            (out / "empty").touch()
            command.append(out / "empty")
        subprocess.run(command, check=True)
        table: list[Record] = []
        for h in ("1", "6"):
            for view in ("five", "whole"):
                base = f"{view}.{h}"
                rows = read(out / (base + ".tsv"))
                table.extend({"horizon": h, "view": view, **row} for row in rows)
                count = next(
                    int(row["n"])
                    for row in rows
                    if row["comparison"] == "author"
                    and row["scope"] == row["group"] == "all"
                )
                if (out / base).stat().st_size != count * 84:
                    raise ValueError("Incomplete witness file")
        if not pilot:
            verify(table, read(ledgers / f"{split}.follow.tsv"))
        with (out / "report.tsv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=list(table[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(table)
        for item in out.iterdir():
            if item.name != "empty":
                item.replace(work / item.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    run(args.split, pilot=args.pilot)
