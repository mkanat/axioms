"""Compare cells and nearest confirmations on separately screened openings."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.collect import Corpus
from ai.training.prose.joint.check.confirm import CELLS, NEAREST, Scoring
from ai.training.prose.joint.check.confirm_report import Pair
from ai.training.prose.joint.check.replay import WIDTH

if TYPE_CHECKING:
    from ai.training.prose.joint.check.confirm import Cut

PATTERN = ("neither", "cells_only", "nearest_only", "both")
KINDS = ("gain", "loss", "decline")


def pattern(c: Cut) -> str:
    """Distinguish retained changes from exact agreement with the author."""
    r = c.record
    return PATTERN[int(r.agrees) + 2 * int(r.chosen == r.offered[NEAREST])]


def role(c: Cut) -> str:
    """Choose development examples for interpretation according to their outcome."""
    group = pattern(c)
    if group == "cells_only":
        if c.record.chosen == c.actual:
            return "gain"
        if c.old == c.actual:
            return "loss"
    if group == "nearest_only" and c.old == c.actual:
        return "decline"
    return ""


def eligible(c: Cut, source: Scoring, labels: list[str]) -> list[str]:
    """Read the screen and alphabetical identities after choices have been filed."""
    names = ["all"]
    if "clear" in labels:
        names.append("clear")
    if "both_absent" in labels:
        names.append("absent")
        if "clear" in labels:
            names.append("clear_absent")
            prefix = source.source.prefix(c.record.number)
            if len(prefix) == WIDTH and all(
                source.letters[x] for x in (*prefix, c.actual, c.old, c.record.chosen)
            ):
                names.append("letters")
    if "other_pages" in labels:
        names.extend("other_" + name for name in tuple(names))
    return names


@dataclass
class Examples:
    """Wait until the fixed ordering of all eligible candidates is established."""

    candidates: dict[str, list[Cut]] = field(default_factory=lambda: defaultdict(list))

    def add(self, c: Cut, letters: bytes) -> None:
        """Require both confirming Masses to be alphabetic for the illustration."""
        name = role(c)
        if name and all(letters[c.record.offered[j]] for j in (CELLS, NEAREST)):
            self.candidates[name].append(c)

    @staticmethod
    def prefer(c: Cut) -> bool:
        """Prefer a second occurrence contributing a further observed position."""
        return (
            role(c) == "decline"
            or c.record.ballots[CELLS].rank > c.record.main.rank // WIDTH
        )

    def save(self, source: Corpus) -> None:
        """Keep the earliest eligible opening on each previously unused article."""
        pages = set()
        selected = {}
        for name in KINDS:
            remaining = [c for c in self.candidates[name] if c.page not in pages]
            favored = [c for c in remaining if self.prefer(c)]
            if remaining:
                choice = (favored or remaining)[0]
                pages.add(choice.page)
                selected[name] = {
                    "eligible": len(remaining),
                    "preferred": len(favored),
                    "cut": choice,
                }
        path = source.work / "illustrations.json"
        path.write_text(json.dumps(selected, indent=2) + "\n", encoding="utf-8")


@dataclass
class Comparison:
    """Count paired gains and losses against One and against the second check."""

    n: int = 0
    pages: int = 0
    previous: int = -1
    one: int = 0
    primary: int = 0
    accepted: int = 0
    nearby: int = 0
    cells: int = 0
    nearest: int = 0
    cells_one: Pair = field(default_factory=Pair)
    nearest_one: Pair = field(default_factory=Pair)
    both: Pair = field(default_factory=Pair)

    def add(self, c: Cut) -> bool:
        """Use the same truth and literal vote in both decisions."""
        if c.page < self.previous or c.record.chosen == c.old:
            raise ValueError("Misordered or unchanged proposal")
        first = c.page != self.previous
        self.previous = c.page
        self.pages += first
        self.n += 1
        p = c.record.chosen == c.actual
        o = c.old == c.actual
        via_cells = c.record.agrees
        via_nearest = c.record.offered[NEAREST] == c.record.chosen
        cells = p if via_cells else o
        nearby = p if via_nearest else o
        self.one += o
        self.primary += p
        self.accepted += via_cells
        self.nearby += via_nearest
        self.cells += cells
        self.nearest += nearby
        self.cells_one.add(cells, o, first=first)
        self.nearest_one.add(nearby, o, first=first)
        self.both.add(cells, nearby, first=first)
        return first

    def report(self, scope: str, kind: str) -> None:
        """Keep intake counts beside exact decisions and paired changes."""
        print(
            scope,
            kind,
            self.n,
            self.pages,
            self.one,
            self.primary,
            self.accepted,
            self.nearby,
            self.cells,
            self.nearest,
            *self.cells_one.values(),
            *self.nearest_one.values(),
            *self.both.values(),
        )


def report(data: Corpus) -> None:
    """Retain first eligible cuts both overall and within the two decisions' overlap."""
    cases = Scoring(data)
    examples = Examples()
    totals: dict[tuple[str, str], Comparison] = defaultdict(Comparison)
    for c, labels in cases.changes():
        groups = eligible(c, cases, labels)
        if data.work.name == "dev" and "other_letters" in groups:
            examples.add(c, cases.letters)
        for scope in groups:
            for kind in ("all", pattern(c)):
                if totals[(scope, kind)].add(c):
                    totals[("first_" + scope, kind)].add(c)
    if data.work.name == "dev":
        examples.save(data)
    print(
        "scope group n pages one primary cells_kept nearest_kept cells nearest "
        "cells_gain cells_loss cells_up cells_down nearest_gain nearest_loss nearest_up nearest_down "
        "cells_over_nearest_gain cells_over_nearest_loss cells_over_nearest_up cells_over_nearest_down"
    )
    for (scope, kind), outcome in totals.items():
        outcome.report(scope, kind)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    report(Corpus(parser.parse_args().dataset))
