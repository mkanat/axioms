"""Score changing the unit of support and equal-vote decisions."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import NamedTuple

from ai.training.recurrence.checks.rebuild import BASE, STUDY

POLICIES = ("ordinary", "first", "last", "reverse")


class Decision(NamedTuple):
    """One pair of answers with provenance in the chosen condition."""

    suffix: str
    mixed: str
    selected: bool
    tied: str


def decide(item: dict[str, str], policy: str) -> Decision:
    """Choose the returning X only with two supporting whole proposals."""
    _, s_tie, _, votes, m_tie, _, start = map(int, item[f"{policy}_votes"].split())
    selected = votes >= 2 and start < 6
    reference = item[f"{policy}_suffix"]
    prediction = item[f"{policy}_move"] if selected else reference
    group = ("untied", "move_tie", "suffix_tie", "both_ties")[2 * s_tie + m_tie]
    return Decision(reference, prediction, selected, group)


@dataclass
class Counts:
    """Count gains and losses on the same prompts and within each page."""

    total: int = 0
    selected: int = 0
    changed: int = 0
    reference: int = 0
    mixed: int = 0
    gains: int = 0
    losses: int = 0
    delta: Counter[int] = field(default_factory=Counter)
    altered: int = 0
    switches: int = 0

    def add(self, r: int, d: Decision, original: Decision, truth: str) -> None:
        """Score one complete candidate against the author's continuation."""
        self.total += 1
        self.selected += d.selected
        self.changed += d.suffix != d.mixed
        direct = truth == d.suffix
        mixed = truth == d.mixed
        self.reference += direct
        self.mixed += mixed
        self.gains += mixed and not direct
        self.losses += direct and not mixed
        self.delta[r] += int(mixed) - int(direct)
        self.altered += original.mixed != d.mixed
        self.switches += original.selected != d.selected

    def summary(self) -> tuple[int, ...]:
        """Keep the numbers of pages and cuts explicit."""
        return (
            self.total,
            self.selected,
            self.changed,
            self.reference,
            self.mixed,
            self.gains,
            self.losses,
            len(self.delta),
            sum(d > 0 for d in self.delta.values()),
            sum(d < 0 for d in self.delta.values()),
            self.altered,
            self.switches,
        )


def run(split: str) -> None:
    """Score after the writer and both interventions have produced every row."""
    with (BASE / "index/words").open(encoding="utf-8") as words:
        ids = {w.rstrip("\n"): str(i) for i, w in enumerate(words)}
    with (STUDY / f"{split}.new").open(encoding="utf-8") as new:
        for word in new:
            ids[word.rstrip("\n")] = str(len(ids))
    folder = STUDY.parent / "checks"
    totals: dict[tuple[str, str], Counts] = defaultdict(Counts)
    with (
        (BASE / f"{split}.txt").open(encoding="utf-8") as text,
        (STUDY / f"{split}.cuts").open(encoding="utf-8") as cuts,
        (folder / f"{split}.tsv").open(encoding="utf-8") as results,
    ):
        current = -1
        line: list[str] = []
        for cut, item in zip(
            cuts, csv.DictReader(results, delimiter="\t"), strict=True
        ):
            r, q = map(int, cut.split())
            if (r, q) != (int(item["row"]), int(item["cut"])) or r < current:
                raise ValueError("Wrong forecast order")
            while current < r:
                current += 1
                line = [ids[w] for w in next(text).casefold().split()]
            segment = line[q : q + 6]
            full = len(segment) == 6
            if not full:
                segment.append("0")
            truth = " ".join(segment)
            original = decide(item, "ordinary")
            for policy in POLICIES:
                d = decide(item, policy)
                totals[("six" if full else "early", policy)].add(r, d, original, truth)
                if full:
                    totals[(original.tied, policy)].add(r, d, original, truth)
    print(
        "group policy n selected changed suffix mixed gains losses pages wins losses_page altered switches"
    )
    for (group, policy), c in sorted(totals.items()):
        print(group, policy, *c.summary())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
