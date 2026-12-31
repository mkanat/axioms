"""Cross-check equal-work comparisons against each book and the literal scorer."""

from __future__ import annotations

import argparse
import csv
import statistics
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.books.prepare import BASE
from ai.training.prose.joint.books.run import study
from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.review import read
from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import compile_program, home

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.joint.review import Record


def net(row: Record) -> int:
    """Signed change in author agreements."""
    return int(row["gain"]) - int(row["loss"])


def inspect(total: Record, sources: Sequence[Record]) -> None:
    """Check the numeric summaries with a separate Python calculation."""
    count = len(sources)
    if int(total["works"]) != count or len({row["work"] for row in sources}) != count:
        raise ValueError("Missing or duplicate works")
    for field in ("n", "before", "after", "gain", "loss", "changed"):
        if int(total[field]) != sum(int(row[field]) for row in sources):
            raise ValueError((field, total))
    n = int(total["n"])
    signed = net(total)
    rates = [100 * net(row) / int(row["n"]) for row in sources]
    positive = [row for row in sources if net(row) > 0]
    removed = sorted(positive, key=lambda row: (-net(row), int(row["work"])))[:3]
    dropped = sum(net(row) for row in removed)
    denominator = sum(int(row["n"]) for row in removed)
    for field, expected in (
        ("up", len(positive)),
        ("down", sum(rate < 0 for rate in rates)),
        ("dropped_n", denominator),
        ("dropped_net", dropped),
    ):
        if int(total[field]) != expected:
            raise ValueError((field, expected, total))
    leave = [
        100 * (signed - net(row)) / (n - int(row["n"]))
        for row in sources
        if int(row["n"]) < n
    ]
    for field, fraction in (
        ("pp", 100 * signed / n),
        ("mean_pp", statistics.fmean(rates)),
        ("sd_pp", statistics.stdev(rates) if count > 1 else None),
        ("low_pp", min(leave) if leave else None),
        ("high_pp", max(leave) if leave else None),
        (
            "rest_pp",
            100 * (signed - dropped) / (n - denominator) if denominator < n else None,
        ),
    ):
        if fraction is None:
            if total[field] != "NA":
                raise ValueError((field, total))
        elif abs(float(total[field]) - fraction) > 0.000000051:
            raise ValueError((field, fraction, total))


def key(row: Record) -> tuple[str, ...]:
    """Identify one source and scope."""
    return tuple(row[k] for k in ("horizon", "baseline", "method", "group"))


def confirm(summary: Sequence[Record], file: Path) -> None:
    """Ensure every detailed row appears exactly once."""
    details: dict[tuple[str, ...], list[Record]] = {}
    for row in read(file):
        details.setdefault(key(row), []).append(row)
    for total in summary:
        inspect(total, details.pop(key(total)))
    if details:
        raise ValueError("Uncounted book details")


def common(summary: Sequence[Record], base: Path, work: Path, split: str) -> None:
    """Share only the sparse answer files and the two literal choices."""
    binary = compile_program("score", WORK)
    for row in summary:
        if (
            row["group"] != "all"
            or row["baseline"] != "one"
            or row["method"] == "three"
        ):
            continue
        h = row["horizon"]
        whole = h == "6"
        mode = "one" if whole else "one_col"
        label = row["method"]
        if label == "original_gap":
            path = work / split / ("main.whole" if whole else "firm.column")
        elif label == "primary":
            path = work / f"{split}.primary"
        else:
            tail = "six" if whole else "next"
            name = tail if label == "combined" else f"{label}_{tail}"
            path = work / f"{split}.{name}"
        data = subprocess.check_output(
            [binary, base, split, mode, "file", path], text=True
        )
        original = next(
            r
            for r in csv.DictReader(data.splitlines(), delimiter=" ")
            if r["group"] == "all"
        )
        for field, name in (
            ("n", "n6" if whole else "n"),
            ("changed", "diff" + h),
            ("before", "base" + h),
            ("after", "trial" + h),
            ("gain", "win" + h),
            ("loss", "lose" + h),
        ):
            if row[field] != original[name]:
                raise ValueError((field, original, row))


def articles(summary: Sequence[Record], split: str) -> None:
    """Reconcile against the pre-existing reports without revisiting all text."""
    work = directory(split, pilot=False)
    initial = read(work / f"{split}.report.tsv")
    earlier = read(WORK / f"{split}.report.tsv")
    selected = read(WORK / f"{split}.both.tsv")
    for row in summary:
        if row["group"] != "all":
            continue
        h, b, m, _ = key(row)
        if b == "strong":
            approach = {
                "combined": "gap_first",
                "gap": "gap_only",
                "rare": "rare_only",
            }[m]
            old = next(
                r for r in selected if r["horizon"] == h and r["method"] == approach
            )
        elif m == "primary":
            old = next(
                r for r in earlier if r["group"] == "all" and r["method"] == "filed"
            )
            if any(
                old[k] != row[k]
                for k in ("n", "before", "after", "changed", "gain", "loss")
            ):
                raise ValueError((old, row))
            continue
        elif m == "original_gap" or m in {"three", "strong"}:
            method = m if m != "original_gap" else ("main" if h == "6" else "firm")
            group = "against_one" if m == "original_gap" else "literal"
            old = next(
                r
                for r in initial
                if r["horizon"] == h and r["group"] == group and r["method"] == method
            )
        else:
            continue
        for k in ("n", "before", "after", "changed", "gain", "loss", "up", "down"):
            if old[("all_" if k in {"n", "before", "after"} else "") + k] != row[k]:
                raise ValueError((old, row))


def run(source: str, split: str) -> None:
    """Keep sources apart and use the same scorer throughout."""
    pilot = source == "pilot"
    books = source != "wiki"
    base = home(pilot=pilot) if pilot or not books else BASE
    work = study(pilot=pilot) if books else WORK
    gap = work / split if books else directory(split, pilot=False)
    dest = study(pilot=pilot)
    with TemporaryDirectory(dir=dest) as path:
        temp = Path(path)
        (temp / "empty").touch()
        subprocess.run(
            [
                program("books/score"),
                base,
                split,
                work,
                gap,
                temp,
                str(int(not books)),
                str(int(books)),
            ],
            check=True,
        )
        summary = read(temp / "summary.tsv")
        if books:
            confirm(summary, temp / "by_work.tsv")
            common(summary, base, work, split)
            (temp / "by_work.tsv").replace(dest / f"{source}.{split}.by_work.tsv")
        else:
            articles(summary, split)
        (temp / "summary.tsv").replace(dest / f"{source}.{split}.tsv")
        print(f"Checked {len(summary)} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("books", "wiki", "pilot"))
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    if args.source == "pilot" and args.split != "dev":
        parser.error("Pilot development only")
    run(args.source, args.split)
