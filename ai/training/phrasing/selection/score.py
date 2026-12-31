"""Audit whether the choice of two procedures helped on the same questions."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.names.run import SOURCES
from ai.training.phrasing.descriptions.run import OUT as NAMES
from ai.training.phrasing.descriptions.score import cases
from ai.training.phrasing.ordering.run import OUT as ORDER
from ai.training.phrasing.ordering.score import references
from ai.training.phrasing.score import Trial, saved, tally
from ai.training.phrasing.selection.run import OUT

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.phrasing.score import Row

METHODS = (
    "described",
    "ordered",
    "available",
    "supported",
    "distinct",
    "selected",
    "opposite",
    "rotated",
)


def verify(rows: list[Row], source: str) -> None:
    """Check the two components against the earlier appraisal data."""
    description = saved(NAMES / f"{source}-test.tsv")
    signed = saved(ORDER / f"{source}-test.tsv")
    if source == "structured":
        description.extend(saved(NAMES / f"{source}-previous.tsv"))
        signed.extend(saved(ORDER / f"{source}-dev.tsv"))
    expected = (880, 240) if source == "structured" else (400, 120)
    for records, n in zip((description, signed), expected, strict=True):
        if len(records) != n or len({r["prompt"] for r in records}) != n:
            raise ValueError("Incomplete or repeated earlier predictions")
    seen = {r["prompt"]: r for r in rows}
    if len(seen) != 1000:
        raise ValueError("Incomplete or repeated pooled predictions")
    for row in description:
        if seen[row["prompt"]]["described"] != row["described"]:
            raise ValueError("Changed ordinary answer")
    for row in signed:
        chosen = seen[row["prompt"]]
        if (
            chosen["ordered"] != row["ordered"]
            or chosen["counterpart"] != row["reflected"]
        ):
            raise ValueError("Changed signed answer")
    print("reproduced", len(description), len(signed))


def rotate(rows: list[Row]) -> None:
    """Use the same number of activations in a different subset of eligible rows."""
    eligible = [r for r in rows if r["ordered"]]
    eligible.sort(key=lambda t: t["prompt"].casefold())
    for row in rows:
        row["rotated"] = row["described"]
    for i, row in enumerate(eligible):
        alternate = eligible[(i + len(eligible) // 2) % len(eligible)]
        if alternate["active"] == "1":
            row["rotated"] = row["ordered"]


def trials(source: str) -> list[Trial]:
    """Score the three earlier panels with a common exact decision."""
    rows = saved(OUT / f"{source}.tsv")
    verify(rows, source)
    rotate(rows)
    key = [*cases("previous"), *cases("test"), *references("test")]
    paired = []
    for i, (q, r) in enumerate(zip(key, rows, strict=True)):
        if int(r["i"]) != i or q.prompt != r["prompt"]:
            raise ValueError("Prompt sequence differs")
        paired.append(Trial(q, {**r, "joint": r["described"]}))
    return paired


def counts(part: Sequence[Trial]) -> Counter[str]:
    """Separate coverage from deciding which of two different answers to write."""
    c: Counter[str] = Counter()
    for t in part:
        left = t.hit("described")
        right = t.hit("ordered")
        c["n"] += 1
        c["eligible"] += bool(t.first("ordered"))
        c["different"] += bool(t.first("ordered")) and t.first("ordered") != t.first(
            "described"
        )
        c["active"] += t.row["active"] == "1"
        c["changed"] += t.first("selected") != t.first("described")
        c["ordinary_only"] += left and not right
        c["signed_only"] += right and not left
        c["both"] += left and right
        c["either"] += left or right
    for block in batched(part, 4):
        c["best_per_prompt"] += all(
            t.hit("described") or t.hit("ordered") for t in block
        )
        c["best_per_block"] += any(
            all(t.hit(name) for t in block) for name in ("ordered", "described")
        )
    return c


def report(source: str) -> None:
    """Compare the selectors overall and by question group after the run."""
    sample = trials(source)
    print("coverage", dict(counts(sample)))
    print("method", *tally(sample, "selected"))
    for method in METHODS:
        print(method, *tally(sample, method).values())
    groups = {t.question.group for t in sample}
    for group in sorted(groups):
        part = [t for t in sample if t.question.group == group]
        print(group, dict(counts(part)))
        for name in ("described", "ordered", "available", "selected"):
            s = tally(part, name)
            print(name, s["right"], s["all"], s["gain"], s["loss"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    report(parser.parse_args().source)
