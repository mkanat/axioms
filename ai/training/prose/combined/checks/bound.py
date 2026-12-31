"""Measure how much missing text is reachable with one observed exchange."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import rows
from ai.training.prose.combined.checks.run import HERE, Trial, build

if TYPE_CHECKING:
    from ai.training.prose.combined.checks.report import Row

MODES = ("all", "sample", "screen")


def stem(mode: str) -> str:
    """Use separate files for a timing sample and a complete search."""
    if mode not in MODES:
        raise ValueError(mode)
    return "bound" if mode == "all" else "bound_" + mode


def calculate(t: Trial, mode: str) -> None:
    """Compile and run only the necessary-condition test."""
    prefix = stem(mode)
    with TemporaryDirectory(dir=t.work) as temp:
        program = Path(temp) / "bounds"
        build(HERE / "bound.cpp", program)
        output = subprocess.run(
            [program, t.base, t.split, "pilot" if t.pilot else "full", t.work, mode],
            check=True,
            stdout=subprocess.PIPE,
            text=True,
        )
    print(output.stdout, end="")
    (t.work / (prefix + ".log")).write_text(output.stdout, encoding="ascii")


def witness(case: Row, actual: Row) -> None:
    """Require our alternative-site search to include the actual displacement."""
    if case["cut"] != actual["cut"] or int(case["hit"]) != 1:
        raise ValueError((case, actual))
    h, w, v = (int(actual[x]) for x in ("h", "w", "v"))
    if actual["source"] == "rest":
        if v != 1 or w != 1 or not (int(case["slot"]) & (1 << h)):
            raise ValueError(("Lost a marked slot", case, actual))
        return
    if not (int(case["recipient"]) & (1 << (5 * h + w - 1))):
        raise ValueError(("Lost a candidate X", case, actual))
    if int(case["checked"]):
        bit = 1 if v < w else 2 if v == w else 4
        if not (int(case["flank" if h + w < 6 else "edge"]) & bit):
            raise ValueError(("Lost a width", case, actual))


def validate(t: Trial, mode: str) -> None:
    """Match exposure totals and every claimed successful exchange."""
    prefix = stem(mode)
    totals = {
        r["group"]: r
        for r in rows(t.work / "exposure.tsv")
        if r["trial"] == "six" and r["scope"] == "new" and r["comparison"] == "one"
    }
    for r in rows(t.work / (prefix + ".tsv")):
        if r["condition"] != "fresh":
            continue
        if r["scope"] not in totals and not int(r["trials"]):
            continue
        target = totals[r["scope"]]
        for key, name in (
            ("n", "trials"),
            ("after", "hits"),
            ("pages", "pages"),
            ("up", "hit_pages"),
        ):
            if target[key] != r[name]:
                raise ValueError((r, target))
    correct = (r for r in rows(t.work / (prefix + "_cases.tsv")) if int(r["hit"]))
    published = (r for r in rows(t.work / "flanks.tsv") if int(r["exact"]))
    count = 0
    for case, actual in zip(correct, published, strict=True):
        witness(case, actual)
        count += 1
    if count != int(totals["all"]["after"]):
        raise ValueError("Different number of successful proposals")
    msg = f"{count} exact transfers checked against placement and width classes"
    print(msg)
    (t.work / (prefix + "_verified.log")).write_text(msg + "\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--mode", choices=MODES, default="all")
    parser.add_argument("--step", choices=("calculate", "validate"), action="append")
    a = parser.parse_args()
    experiment = Trial(a.split, a.pilot)
    for step in a.step or ("calculate", "validate"):
        if step == "calculate":
            calculate(experiment, a.mode)
        else:
            validate(experiment, a.mode)
