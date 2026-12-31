"""Compare proposed placements against swaps and unordered origin partners."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.alternates.placement.novel import proposed, variants
from ai.training.alternates.placement.offers import band
from ai.training.alternates.placement.outcomes import (
    Outcome,
    assignments,
    outcomes,
    read,
)
from ai.training.alternates.references import confirmed
from ai.training.alternates.shared import direct, pair
from ai.training.alternates.support import read as support
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.placement.offers import Item
    from ai.training.alternates.placement.outcomes import Prediction, Sequence, Written


@dataclass(slots=True)
class Score:
    """Evaluate every recipient, counting a missing proposal as a miss."""

    n: int = 0
    issued: int = 0
    found: int = 0
    twice: int = 0
    control: int = 0
    control_found: int = 0
    control_twice: int = 0
    both: int = 0

    def add(self, own: Outcome | None, other: Outcome | None) -> None:
        """Count recipient spellings once irrespective of their usage frequencies."""
        self.n += 1
        self.issued += own is not None
        self.control += other is not None
        a, b = own or Outcome(), other or Outcome()
        self.found += a.pages > 0
        self.control_found += b.pages > 0
        self.twice += a.pages > 1
        self.control_twice += b.pages > 1
        self.both += a.pages > 0 and b.pages > 0

    def report(self) -> tuple[int, ...]:
        """Keep all denominators adjacent to their scores."""
        return (
            self.n,
            self.issued,
            self.found,
            self.twice,
            self.control,
            self.control_found,
            self.control_twice,
            self.both,
        )


def choice(r: Written, task: str) -> Prediction:
    """Treat a known first word as a separate two-word challenge."""
    return r.bridge if task == "bridge" else r.fresh


def key(x: int, r: Written, task: str) -> Sequence:
    """Get the exact sequence for scoring, including a possible End."""
    return choice(r, task).sequence(x, 1 if task == "word" else 2)


class Evaluation:
    """First verify the crossed comparison, then evaluate its alternative placements."""

    def __init__(self, split: str) -> None:
        """Read frozen forecasts once."""
        self.records = read()
        self.changed_case = variants(proposed(self.records))
        self.forms = registry()
        self.supports = support()
        self.joint = direct("open")
        self.hits = outcomes(split)
        self.labels = confirmed(split)
        self.results: dict[tuple[str, str], Score] = defaultdict(Score)

    def groups(self, item: Item) -> list[str]:
        """Apply requirements to both possible assignments before checking hits."""
        x, y, r, z, _, strength = item
        forms, labels = self.forms, self.labels
        if band(forms[x]) != band(forms[r]) or band(forms[y]) != band(forms[z]):
            raise ValueError("Mismatched recipients or donors")
        if not self.records[(x, y)].eligible or not self.records[(r, z)].eligible:
            raise ValueError("Invalid proposal")
        if not self.records[(x, z)].eligible or not self.records[(r, y)].eligible:
            return []
        groups = ["eligible", self.supports[pair(x, y)].group(strength)]
        if self.hits[(x, 0, 0)].tokens:
            groups.append("observed")
        if all(self.joint[pair(u, w)].pages == 0 for u in (x, r) for w in (y, z)):
            groups.append("apart")
        if x in labels and y in labels and labels[x].separate(labels[y]):
            groups.append(
                "shared_reference"
                if labels[x].target == labels[y].target
                else "other_reference"
            )
        if strength >= 2:
            groups.append("strong")
        return groups

    def paired(self, item: Item, task: str) -> Iterator[str]:
        """Inspect comparisons where both donors have a proposal."""
        x, y, r, z, *_ = item
        a, b, c, d = (self.records[p] for p in ((x, y), (x, z), (r, y), (r, z)))
        own, swap = key(x, a, task), key(x, b, task)
        if own not in self.hits or swap not in self.hits:
            return
        yield "both_issue"
        k = "word" if task == "copied" else task
        if (
            key(x, a, k) not in self.changed_case
            and key(x, b, k) not in self.changed_case
        ):
            yield "folded"
        if own != swap:
            yield "different"
            if task != "word" and own[1] == swap[1]:
                yield "common_first"
            if own[1:] == key(r, c, task)[1:] and swap[1:] == key(r, d, task)[1:]:
                yield "fixed"
        left, right = choice(a, task), choice(b, task)
        if left.ties == right.ties == 1:
            yield "unique"
        if min(left.votes, right.votes) >= 2:
            yield "supported"

    def inspect(self, item: Item) -> None:
        """Retain abstentions in the main denominators."""
        x, y, _, z, v, _ = item
        groups = self.groups(item)
        if not groups:
            return
        for task in ("word", "copied", "bridge"):
            actual = self.hits.get(key(x, self.records[(x, y)], task))
            control = self.hits.get(key(x, self.records[(x, z)], task))
            for group in (*groups, *self.paired(item, task)):
                self.results[(task, group)].add(actual, control)
            if v >= 0:
                loose = self.hits.get(key(x, self.records[(x, v)], task))
                self.results[(task, "loose")].add(actual, loose)
                if y != v:
                    self.results[(task, "other_loose")].add(actual, loose)


def run(split: str) -> None:
    """Measure placement separately for all assignments and stricter comparisons."""
    evaluation = Evaluation(split)
    for row in assignments():
        evaluation.inspect(row)
    print("task group recipients issued found twice control found twice both")
    for (task, group), score in sorted(evaluation.results.items()):
        print(task, group, *score.report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
