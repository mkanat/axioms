"""Count paired outcomes for every change and for articles outside the exploratory sample."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from math import fsum
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.collect import Corpus
from ai.training.prose.joint.check.confirm import CELLS, SILENT, Scoring
from ai.training.prose.joint.check.hold import Group
from ai.training.prose.joint.check.replay import CHOICES

if TYPE_CHECKING:
    from ai.training.prose.joint.check.confirm import Cut

COMPARISONS = (
    "all",
    "sample",
    "other_changes",
    "other_pages",
    "x_absent",
    "outside_ending",
    "xy_absent",
)
CONTROLS = ("all", "other_pages", "first_all", "first_other_pages")


@dataclass
class Pair:
    """Count paired changes and update page directions without retaining all rows."""

    gain: int = 0
    loss: int = 0
    up: int = 0
    down: int = 0
    delta: int = 0

    def add(self, left: int, right: int, *, first: bool) -> None:
        """Revise the current article's sign when a later edit changes it."""
        if first:
            self.delta = 0
        if left == right:
            return
        self.gain += left > right
        self.loss += left < right
        before = self.delta
        self.delta += left - right
        self.up += int(self.delta > 0) - int(before > 0)
        self.down += int(self.delta < 0) - int(before < 0)

    def values(self) -> tuple[int, ...]:
        """Return the four paired measurements."""
        return self.gain, self.loss, self.up, self.down


@dataclass
class Policy:
    """Use a preserved vote as a check on the original choice."""

    method: int
    raw: int = 0
    kept: int = 0
    correct: int = 0
    one: Pair = field(default_factory=Pair)
    primary: Pair = field(default_factory=Pair)
    cells: Pair = field(default_factory=Pair)

    def add(self, cut: Cut, *, first: bool) -> None:
        """Count every author miss, even when the two changes both miss."""
        y = cut.record.offered[self.method]
        primary = cut.record.chosen == cut.actual
        one = cut.old == cut.actual
        agree = y == cut.record.chosen
        trial = primary if agree else one
        best = primary if cut.record.agrees else one
        self.raw += (cut.old if y == SILENT else y) == cut.actual
        self.kept += agree
        self.correct += trial
        self.one.add(trial, one, first=first)
        self.primary.add(trial, primary, first=first)
        self.cells.add(best, trial, first=first)


class Scope:
    """Count at most one first change per evaluation article within each group."""

    def __init__(self, *, all_methods: bool) -> None:
        """Allocate every policy or only the cells check for descriptive groups."""
        indices = range(len(CHOICES)) if all_methods else (CELLS,)
        self.policies = [Policy(k) for k in indices]
        self.last = -1
        self.pages = 0
        self.n = 0
        self.one = 0
        self.primary = 0

    def add(self, cut: Cut) -> bool:
        """Keep the original article order, even across gaps in a subgroup."""
        if cut.page < self.last:
            raise ValueError("Unordered articles")
        first = cut.page != self.last
        self.last = cut.page
        self.pages += first
        self.n += 1
        self.one += cut.old == cut.actual
        self.primary += cut.record.chosen == cut.actual
        for policy in self.policies:
            policy.add(cut, first=first)
        return first

    def report(self, label: str) -> None:
        """Print the individual controls and paired changes."""
        for p in self.policies:
            if (
                p.correct - self.one != p.one.gain - p.one.loss
                or p.correct - self.primary != p.primary.gain - p.primary.loss
            ):
                raise ValueError("Inconsistent paired results")
            print(
                label,
                CHOICES[p.method],
                self.n,
                self.pages,
                self.one,
                self.primary,
                p.raw,
                p.kept,
                p.correct,
                *p.one.values(),
                *p.primary.values(),
                *p.cells.values(),
            )

    def full(self, prior: tuple[int, int, int]) -> None:
        """Outside the recorded changes every rule makes exactly One's first choice."""
        n, pages, old = prior
        for p in self.policies:
            print(
                CHOICES[p.method],
                n,
                pages,
                old,
                old + self.primary - self.one,
                old + p.correct - self.one,
                p.kept,
                *p.one.values(),
            )


class Matched:
    """Withhold the same number of primary changes within comparable groups."""

    def __init__(self) -> None:
        """Retain the ordinary ballot, and separately two characteristics of One."""
        self.buckets: dict[tuple[int, ...], Group] = defaultdict(Group)

    def add(self, cut: Cut, *, literal: bool) -> None:
        """Use the group size as measured here, after writing."""
        key = cut.key() + (cut.literal if literal else ())
        self.buckets[key].add(
            int(cut.old == cut.actual) - int(cut.record.chosen == cut.actual),
            hold=not cut.record.agrees,
        )

    def report(self, scope: str, source: str) -> None:
        """List variable groups separately from decisions determined by the grouping."""
        values = list(self.buckets.values())
        variable = [v for v in values if 0 < v.held < v.n]
        print(
            scope,
            source,
            sum(v.n for v in values),
            sum(v.held for v in values),
            sum(v.observed for v in values),
            f"{fsum(v.expected() for v in values):.3f}",
            sum(v.held for v in variable),
            sum(v.observed for v in variable),
            f"{fsum(v.expected() for v in variable):.3f}",
        )


def record(control: dict[tuple[str, str], Matched], scope: str, c: Cut) -> None:
    """Keep comparable ordinary evidence on all pages and nonsampled pages."""
    if scope in CONTROLS:
        control[(scope, "ordinary")].add(c, literal=False)
        control[(scope, "plus_literal")].add(c, literal=True)


def report(source: Corpus) -> None:
    """Score on every opening and on the prespecified article and support subsets."""
    cases = Scoring(source)
    totals: dict[str, Scope] = {}
    matched: dict[tuple[str, str], Matched] = defaultdict(Matched)
    for c, labels in cases.changes():
        for group in labels:
            if group not in totals:
                totals[group] = Scope(all_methods=group in COMPARISONS)
                totals["first_" + group] = Scope(all_methods=group in COMPARISONS)
            record(matched, group, c)
            if totals[group].add(c):
                totals["first_" + group].add(c)
                record(matched, "first_" + group, c)
    if totals["sample"].n != len(cases.sample) or totals["sample"].pages != len(
        cases.used
    ):
        raise ValueError("Missing sample or article")
    print("method cuts pages one primary trial kept gain loss up down")
    totals["all"].full(cases.complete())
    print(
        "scope method n pages one primary raw kept trial one_gain one_loss one_up one_down primary_gain primary_loss primary_up primary_down cells_gain cells_loss cells_up cells_down"
    )
    for scope, total in totals.items():
        total.report(scope)
    print(
        "scope evidence n withheld net mean variable_withheld variable_net variable_mean"
    )
    for (scope, name), counts in matched.items():
        counts.report(scope, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    report(Corpus(parser.parse_args().dataset))
