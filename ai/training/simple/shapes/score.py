"""Evaluate all positions, expressions and both directions before selecting excerpts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.outcomes import (
    Knowledge,
    Measure,
    Outcome,
    Slices,
    combine,
    population,
    source_groups,
)
from ai.training.simple.shapes.rows import ARTICLES, WORK
from ai.training.simple.shapes.sheet import trials
from ai.training.simple.shapes.write import ROLES

if TYPE_CHECKING:
    from pathlib import Path
    from typing import TextIO

    from ai.training.simple.shapes.sheet import Trial


class Screen:
    """Keep one bit per page for paired counts on a fixed evaluation partition."""

    def __init__(self, name: str, roles: tuple[str, ...]) -> None:
        """Give every method the same opportunities."""
        self.name = name
        self.roles = roles
        self.groups: dict[str, int] = defaultdict(int)
        self.rows = {r: dict.fromkeys(Outcome._fields, 0) for r in roles}
        self.n = 0

    def add(self, groups: set[str], outcomes: dict[str, Outcome]) -> None:
        """Require an answer from each method even on abstention."""
        if self.rows.keys() != outcomes.keys():
            raise ValueError("Incomplete comparison")
        bit = 1 << self.n
        self.n += 1
        for group in groups:
            self.groups[group] |= bit
        for role, values in outcomes.items():
            current = self.rows[role]
            for k, v in zip(Outcome._fields, values, strict=True):
                if v:
                    current[k] |= bit

    def summarize(self, out: TextIO, contrasts: TextIO, base: str) -> None:
        """Count paired disagreements against a declared primary method."""
        first = self.rows[base]
        for group, bits in sorted(self.groups.items()):
            for role, values in self.rows.items():
                print(
                    self.name,
                    group,
                    role,
                    *((bits & x).bit_count() for x in values.values()),
                    sep="\t",
                    file=out,
                )
                if role == base:
                    continue
                issued = bits & first["acted"] & values["acted"]
                for label in ("exact", "site", "insert", "whole"):
                    a, b = first[label], values[label]
                    won, lost = a & ~b, b & ~a
                    print(
                        self.name,
                        group,
                        base,
                        role,
                        label,
                        bits.bit_count(),
                        (bits & won).bit_count(),
                        (bits & lost).bit_count(),
                        issued.bit_count(),
                        (issued & won).bit_count(),
                        (issued & lost).bit_count(),
                        sep="\t",
                        file=contrasts,
                    )

    def submit(
        self, trial: Trial, k: Knowledge, groups: set[str], *, split: bool
    ) -> dict[str, Outcome]:
        """Compare a complete set of proposals for one supplied direction."""
        proposals = trial.responses(split=split)
        if not proposals:
            return {}
        measure = Measure(trial, k, split=split)
        outcomes = {r: measure.evaluate(m) for r, m in proposals.items()}
        self.add(source_groups(trial, k, groups, split=split), outcomes)
        return outcomes


class Study:
    """Conduct separate counts for each direction and for success on the same page."""

    def __init__(self, k: Knowledge, roles: tuple[str, ...]) -> None:
        """Initialize the screens before exposing references."""
        self.k = k
        self.slices = Slices(k)
        self.population: Counter[str] = Counter()
        self.split = Screen("split", roles)
        self.join = Screen("join", roles)
        self.both = Screen("both", roles)

    def record(self, trial: Trial) -> set[str]:
        """Compare a pair of introductions and retain all outcomes."""
        self.population.update(population(trial))
        m = trial.local(split=True)
        groups = self.slices.aligned(trial, m) if m else set()
        self.population.update(groups)
        x = self.split.submit(trial, self.k, groups, split=True)
        y = self.join.submit(trial, self.k, groups, split=False)
        if x and y:
            pair_groups = source_groups(trial, self.k, groups, split=False)
            if "contained" in pair_groups:
                pair_groups.remove("contained")
                pair_groups.add("join_contains")
            self.both.add(pair_groups, combine(x, y))
        return groups

    def summarize(self, folder: Path, base: str) -> None:
        """Save counts separately for assigned pages and completed tasks."""
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / "population.tsv").open("w", encoding="utf-8") as out:
            for group, n in sorted(self.population.items()):
                print(group, n, sep="\t", file=out)
        with (
            (folder / "scores.tsv").open("w", encoding="utf-8") as scores,
            (folder / "contrasts.tsv").open("w", encoding="utf-8") as contrasts,
        ):
            print("task", "group", "role", *Outcome._fields, sep="\t", file=scores)
            print(
                "task",
                "group",
                "base",
                "alternative",
                "comparison",
                "n",
                "won",
                "lost",
                "both_acted",
                "won_given_both",
                "lost_given_both",
                sep="\t",
                file=contrasts,
            )
            for s in (self.split, self.join, self.both):
                s.summarize(scores, contrasts, base)


def score(
    k: Knowledge,
    part: str,
    roles: tuple[str, ...] = ROLES,
    base: str = "across",
    folder: str = "",
) -> None:
    """Run one complete evaluation per publication order."""
    for mirror in (False,) if part == "prompts" else (False, True):
        out = WORK / part / folder / ("mirror" if mirror else "main")
        study = Study(k, roles)
        for trial in trials(
            part, k.data.end, mirror=mirror, roles=roles, folder=folder
        ):
            study.record(trial)
        study.summarize(out, base)
        print(out, study.population, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    evidence = Knowledge.training(load())
    for name in args.part:
        score(evidence, name)
