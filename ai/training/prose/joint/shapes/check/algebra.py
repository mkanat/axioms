"""Verify report identities, including comparisons with the separate literal writers."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import NamedTuple

from ai.training.prose.joint.shapes.check.cells import METHODS


class Row(NamedTuple):
    """Twelve counts for a paired comparison of two first decisions."""

    pages: int
    n: int
    possible: int
    base: int
    correct: int
    changed: int
    gain: int
    loss: int
    pages_up: int
    pages_down: int
    max_page: int
    min_page: int

    def valid(self) -> bool:
        """Check bounds on successes, changed orders and article totals."""
        return (
            0 < self.pages <= self.n
            and 0 <= self.possible <= self.n
            and 0 <= self.gain <= self.correct <= self.n
            and 0 <= self.loss <= self.base <= self.n
            and self.gain + self.loss <= self.changed <= self.n
            and self.correct + self.loss == self.base + self.gain
            and 0 <= self.pages_up <= self.gain
            and 0 <= self.pages_down <= self.loss
            and self.pages_up + self.pages_down <= self.pages
            and 0 <= self.max_page <= self.gain
            and 0 <= -self.min_page <= self.loss
            and bool(self.max_page) == bool(self.pages_up)
            and bool(self.min_page) == bool(self.pages_down)
            and self.pages_up + self.pages_down * self.min_page
            <= self.correct - self.base
            <= self.pages_up * self.max_page - self.pages_down
        )

    def inverse(self) -> Row:
        """Exchange the two decisions without changing the observations."""
        return Row(
            self.pages,
            self.n,
            self.possible,
            self.correct,
            self.base,
            self.changed,
            self.loss,
            self.gain,
            self.pages_down,
            self.pages_up,
            -self.min_page,
            -self.max_page,
        )


def verify(path: Path) -> None:
    """Check every row plus identities across related groups."""
    table: dict[tuple[str, str], Row] = {}
    with path.open(encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        if tuple(next(reader)) != ("group", "method", *Row._fields):
            raise ValueError("Unexpected fields")
        for g, m, *columns in reader:
            item = Row(*map(int, columns))
            if (g, m) in table or not item.valid():
                raise ValueError(f"Bad or duplicate row {g}/{m}")
            table[(g, m)] = item
    methods = (*METHODS, "short", "three", "strong")
    groups = {g for g, _ in table}
    if len(table) != len(methods) * len(groups):
        raise ValueError("Missing methods")
    compare(table, methods, groups)
    partitions(table, methods)
    print(len(table), "rows", len(groups), "groups, arithmetic checks passed")


def compare(
    table: dict[tuple[str, str], Row], methods: tuple[str, ...], groups: set[str]
) -> None:
    """Verify that changing the reference leaves each method's total unchanged."""
    comparisons = {
        "first": "ties",
        "short": "ties_vs_short",
        "singles": "ties_vs_singles",
        "strong": "ties_vs_strong",
    }
    baseline = {v: k for k, v in comparisons.items()} | {"strong_among_ties": "strong"}
    for g in groups:
        prior = table[(g, baseline.get(g, "first"))]
        if prior.base != prior.correct or any(prior[5:]):
            raise ValueError(f"Self comparison moved in {g}")
        for m in methods:
            x = table[(g, m)]
            if x[:4] != prior[:4]:
                raise ValueError(f"Changed denominator in {g}/{m}")
            if g == "first_on_page" and (
                x.n != x.pages
                or x.pages != table[("ties", m)].pages
                or x.gain != x.pages_up
                or x.loss != x.pages_down
            ):
                raise ValueError(f"Inconsistent first article outcome for {m}")
    for left, g in comparisons.items():
        for right, h in comparisons.items():
            if table[(g, right)] != table[(h, left)].inverse():
                raise ValueError(f"Pair does not reverse for {left}/{right}")
        for m in methods:
            t, x = table[("ties", m)], table[(g, m)]
            if (t[:3], t.correct) != (x[:3], x.correct):
                raise ValueError(f"Different tied outcomes for {left}/{m}")


def partitions(table: dict[tuple[str, str], Row], methods: tuple[str, ...]) -> None:
    """Disjoint groups recombine to give the original totals."""
    for m in methods:
        for whole, sub in (
            ("ties", ("w1", "w2", "w3", "w4")),
            ("pairs_and_adjacent", ("saturated", "unresolved_pairs")),
        ):
            total = tuple(sum(table[(g, m)][j] for g in sub) for j in range(1, 8))
            if total != table[(whole, m)][1:8]:
                raise ValueError(f"Partition totals differ for {whole}/{m}")
    for m in (*METHODS, "short"):
        t, a = table[("ties", m)], table[("answer_among_ties", m)]
        if a.n != t.possible or a[2:5] != t[2:5] or a[6:] != t[6:]:
            raise ValueError(f"Correct outside tied candidates for {m}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    verify(parser.parse_args().report)
