"""Reconcile independent count and membership tables for every issued comparison."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.requests import DATA, location

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

GROUPS = {
    "all": "all_labels",
    "pairs": "paired",
    "long": "long",
    "outside": "outside_prompt",
    "in_prompt": "contiguous",
    "stop": "terminal",
    "before": "nonterminal",
}
COLUMNS = {
    "requests": "n",
    "pages": "pages",
    "next": "first",
    "exact": "exact",
    "different": "changed",
    "gain_next": "win1",
    "loss_next": "lose1",
    "gain": "win",
    "loss": "loss",
    "correct_length": "right_end",
    "exact_end": "right_stop",
    "passed": "passed",
    "limited": "limited",
    "pages_up": "up",
    "pages_down": "down",
    "net_without_best_ten": "net_without_ten",
}

INVARIANTS = {
    "length": ("length", "length_edges"),
    "first": ("head", "edges", "length_edges"),
    "last": ("tail",),
    "head": ("head",),
    "letter": ("last_word", "edges", "length_edges"),
    "edges": ("edges", "length_edges"),
    "both_width": ("length_edges",),
}


def lines(path: Path) -> Iterator[dict[str, str]]:
    """Read report rows by name so independent column order is immaterial."""
    with path.open(encoding="utf-8") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def invariant(path: Path) -> None:
    """Check that rotating without changing any control input preserves every reply."""
    available = {(r["writer"], r["hold"]): r for r in lines(path)}
    expected = [
        ("control-" + name, prop)
        for name, props in INVARIANTS.items()
        for prop in props
    ]
    for key in expected:
        r = available[key]
        if (
            r["n"] != r["same_output"]
            or r["first"] != r["other_first"]
            or not r["exact"] == r["other_exact"] == r["both_exact"]
        ):
            raise ValueError(("A deterministic control changed under rotation", key))
    print(len(expected), "control rotations preserve every reply")


def verify(here: Path, there: Path, prefix: str) -> None:
    """Verify source digests, then compare the paired and missingness counts."""
    controls = {
        row["writer"]: row["sha256"] for row in lines(here / f"{prefix}.inputs.tsv")
    }
    answers = 0
    mode = prefix.split(".")[1]
    for line in (there / f"{prefix}.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if not name.endswith(f".{mode}.tsv"):
            continue
        method = name.split("/")[-1].split(".")[1]
        if controls[method] != digest:
            raise ValueError(("Input mismatch", name))
        answers += 1
    results = {
        (r["group"], r["writer"]): r for r in lines(here / f"{prefix}.groups.tsv")
    }
    groups = set()
    for other in lines(there / f"{prefix}.scores.tsv"):
        key = GROUPS[other["group"]], other["rule"]
        row = results[key]
        if row["base"] != "shared" or key in groups:
            raise ValueError(("Wrong reference", key))
        groups.add(key)
        for outside, inside in COLUMNS.items():
            if row[inside] != other[outside]:
                raise ValueError((key, inside, row[inside], outside, other[outside]))
        if int(other["ends"]) != int(row["n"]) - int(row["real"]):
            raise ValueError((key, "last-position count"))
        if int(other["early_end"]) != int(row["immediate"]) - int(row["right_stop"]):
            raise ValueError((key, "premature End"))
    if sum(g == "paired" for g, _ in groups) != answers:
        raise ValueError("Not all comparisons included")
    print(
        prefix,
        answers,
        "matching deliveries,",
        len(groups),
        "groups,",
        len(COLUMNS) + 2,
        "counts each",
    )


def run(split: str, mode: str, *, pilot: bool = False) -> None:
    """Compare one whole set of ledgers with the independently implemented scorer."""
    folder = location(split, pilot=pilot)
    there = DATA / "write"
    verify(folder, there / "pilot" if pilot else there, f"{split}.{mode}")
    if mode == "blank":
        invariant(folder / f"{split}.blank.swaps.tsv")


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("mode", choices=("blank", "prefix"))
    cmd.add_argument("--pilot", action="store_true")
    args = cmd.parse_args()
    run(args.split, args.mode, pilot=args.pilot)
