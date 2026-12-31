"""Cross-check the aggregate reports and the direct study's original counts."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.simple.align.open.cache import STUDY
from ai.training.simple.align.open.search import TRIALS, verify
from ai.training.simple.align.prepare import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Key = tuple[str, str, str, str, str]
type Fields = dict[str, str]
type Table = dict[Key, Fields]


def records(path: Path) -> Iterator[Fields]:
    """Read one row of named counts at a time."""
    with path.open(encoding="utf-8") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def key(row: Fields, condition: str) -> Key:
    """Compare named panels on identical questions and rankings."""
    return row["projection"], condition, row["cohort"], row["group"], row["method"]


def check_direct(original: Path, table: Table) -> int:
    """Require equality even on ties, abstentions and case-sensitive groups."""
    n = 0
    for row in records(original / "report.tsv"):
        if row["from"] != "simple":
            continue
        address = key(row, "paired")
        measured = table[address]
        for name, value in row.items():
            if measured.get(name) and measured[name] != value:
                raise ValueError(f"Direct count changed for {address}, {name}")
        n += 1
    if n == 0:
        raise ValueError("Missing original results")
    return n


def check_dropout(table: Table, address: Key, row: Fields) -> None:
    """Allow one unit of rounding error in each fractional tally."""
    parts = [
        table.get(key(row, name), {}) for name in ("dropout_absent", "dropout_present")
    ]
    for name, value in list(row.items())[5:]:
        if (
            value
            and abs(float(value) - sum(float(r.get(name, 0)) for r in parts)) > 0.000002
        ):
            raise ValueError(f"Dropout totals disagree for {address}, {name}")


def check_subsets(table: Table) -> None:
    """Verify all decompositions, nested restrictions and shared admissions."""
    for address, row in table.items():
        mask, condition, cohort, group, method = address
        if condition == "dropout":
            check_dropout(table, address, row)
        if condition == "dropout_absent" and (
            int(row["correct"]) or int(row["admitted"])
        ):
            raise ValueError("Absent linked page received credit")
        if cohort == "both":
            for name in ("n", "admitted", "correct", "links", "proposed", "outsider"):
                total = sum(
                    int(table.get((mask, condition, t, group, method), {}).get(name, 0))
                    for t in ("same", "different")
                )
                if total != int(row[name]):
                    raise ValueError(f"Cohorts disagree for {address}, {name}")
        if condition in {"scaled", "fixed"}:
            base = table[key(row, condition + "_base")]
            if row["admitted"] != base["admitted"] or int(row["correct"]) > int(
                base["correct"]
            ):
                raise ValueError(f"Changed admission or unexpected gain for {address}")
        if method == "places":
            for suffix in ("", "_correct"):
                counts = [
                    int(row[x + suffix])
                    for x in ("unique", "mutual", "strict", "mutual4", "mutual8")
                ]
                if counts != sorted(counts, reverse=True):
                    raise ValueError(f"Inconsistent restrictions for {address}")


def check(part: str, study: Path = STUDY, work: Path = WORK) -> None:
    """Compare all rows, including those outside the printed tables."""
    current = study / part
    verify(current / "out")
    table = {key(row, row["condition"]): row for row in records(current / "report.tsv")}
    n = check_direct(work / part, table)
    check_subsets(table)
    count = 0
    for change in records(current / "transitions.tsv"):
        start, end = change["condition"].split("/")
        before = table[key(change, start)]
        after = table[key(change, end)]
        if (
            change["before"] != before["correct"]
            or change["after"] != after["correct"]
            or change["n"] != before["n"]
            or change["n"] != after["n"]
        ):
            raise ValueError("Transition disagrees with accuracy table")
        count += 1
    print(
        part, n, "direct panels,", len(table), "summary rows,", count, "changes checked"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=TRIALS)
    args = parser.parse_args()
    check(args.part)
