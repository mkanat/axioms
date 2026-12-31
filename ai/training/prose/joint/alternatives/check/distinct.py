"""Count supported alternatives by context, by article and by both."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.joint.alternatives.check.pilot import (
    PROSE,
    SCRATCH,
    STUDY,
    load,
    offered,
)
from ai.training.prose.joint.alternatives.check.reference import GROUPS, calculate

if TYPE_CHECKING:
    from ai.training.prose.joint.alternatives.check.reference import Table

HERE = Path(__file__).parent
PROGRAM = SCRATCH / "distinct"
RESULTS = HERE / "results"
HEADER = "horizon\tview\tscope\tgroup\tminimum\tunit\tn\tbefore\tafter\tgain\tloss"
FIELDS = ("n", "before", "after", "gain", "loss")


def build() -> None:
    """Compile only the independent counter."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / "distinct.cpp",
            "-o",
            PROGRAM,
        ],
        check=True,
    )


def read(path: Path) -> Table:
    """Reject missing, repeated or incorrectly paired counts."""
    table: Table = {}
    with path.open(encoding="utf-8") as stream:
        if stream.readline().rstrip() != HEADER:
            raise ValueError(f"Unexpected header in {path}")
        for h, view, screen, group, minimum, unit, *rest in csv.reader(
            stream, delimiter="\t"
        ):
            key = int(h), view, screen, group, int(minimum), unit
            n, before, after, gain, loss = map(int, rest)
            if (
                key in table
                or before + gain != after + loss
                or not 0 <= loss <= before <= n
                or not 0 <= gain <= after <= n
                or before + gain > n
            ):
                raise ValueError((path, key, rest))
            table[key] = n, before, after, gain, loss
    if len(table) != 384:
        raise ValueError(f"Incomplete unit table in {path}")
    return table


def reconcile(issued: Path, table: Table, horizon: int) -> None:
    """Require all per-cut counts to agree with the original evaluation."""
    original: Table = {}
    thresholds = {"other": 1, "two_others": 2}
    for view in ("whole", "five"):
        path = issued / f"{view}.{horizon}.tsv"
        with path.open(encoding="utf-8") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                group = row["group"]
                if group not in GROUPS or row["comparison"] not in thresholds:
                    continue
                minimum = thresholds[row["comparison"]]
                key = horizon, view, row["scope"], group, minimum, "cuts"
                if key in original:
                    raise ValueError(f"Duplicate cell {key!r}")
                original[key] = tuple(int(row[k]) for k in FIELDS)
    for key, values in table.items():
        if key[1] != "five_only" and key[-1] == "cuts":
            reported = original.pop(key, (0,) * 5)
            if reported != values:
                raise ValueError((key, reported, values))
    if original:
        raise ValueError(f"Missing cells {original!r}")


def compare_pilot(table: Table) -> None:
    """Recompute every pilot cell directly from the original submitted replies."""
    train, rows, letters = load()
    direct: Table = {}
    for h in (1, 6):
        direct.update(calculate(rows, offered(h, rows, train), letters, h))
    if direct.keys() != table.keys():
        raise ValueError("Different pilot cells")
    for key, values in direct.items():
        if table[key] != values:
            raise ValueError((key, values, table[key]))
    print(len(direct), "pilot panels confirmed using article sets")


def run(partition: str) -> None:
    """Compare on a single released partition."""
    build()
    issued = STUDY / partition
    pilot = partition == "pilot"
    split = "dev" if pilot else partition
    root = PROSE / "pilot" if pilot else PROSE.parent
    output = SCRATCH / partition
    output.mkdir(exist_ok=True)
    counts = [
        (
            "horizon\tview\tchanges\tdistinct\trepeated\tmultiple_articles\tsampled"
            "\treplaced\tzero_before\tzero_after\tearly_before\tearly_after"
            "\tsilent_before\tsilent_after\tauthor_end\n"
        )
    ]
    table: Table = {}
    for horizon in (1, 6):
        path = output / f"{horizon}.tsv"
        result = subprocess.run(
            [
                PROGRAM,
                root,
                split,
                STUDY.parent / "pilot" if pilot else STUDY.parent,
                issued,
                str(horizon),
                path,
                partition,
            ],
            capture_output=False,
            stdout=subprocess.PIPE,
            text=True,
            check=True,
        )
        unit = read(path)
        reconcile(issued, unit, horizon)
        counts.append(result.stdout)
        table.update(unit)
    if pilot:
        compare_pilot(table)
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / f"{partition}.tsv").open("w", encoding="utf-8") as stream:
        print(HEADER, file=stream)
        for key, values in sorted(table.items()):
            print(*key, *values, sep="\t", file=stream)
    (RESULTS / f"{partition}.groups.tsv").write_text("".join(counts), encoding="utf-8")
    print("".join(counts), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("partition", choices=("pilot", "dev", "test"))
    run(parser.parse_args().partition)
