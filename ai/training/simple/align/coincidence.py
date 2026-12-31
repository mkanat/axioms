"""Measure aggregate agreement even where projected spellings fail to identify a page."""

from __future__ import annotations

import argparse
import csv
import itertools
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING

from ai.training.simple.align import compare, disjoint, ledger, prepare, score

if TYPE_CHECKING:
    from pathlib import Path

RULES = ("word", "unordered", "ordered", "opposite", "signed", "reflected")
type Term = tuple[int, ...]
type Sets = dict[str, set[Term]]


def evidence(words: disjoint.Words, table: disjoint.Lookup, *, ordinary: bool) -> Sets:
    """Collect all first-use positions independently of support frequencies."""
    positions: dict[int, int] = {}
    for i, w in enumerate(words):
        if w in table:
            positions.setdefault(table[w], i)
    result: Sets = {rule: set() for rule in RULES}
    result["word"] = {(x,) for x in positions}
    for a, b in itertools.combinations(sorted(positions), 2):
        d = positions[b] - positions[a]
        if abs(d) > disjoint.MAX_DISTANCE:
            continue
        sign = 1 if d > 0 else -1
        result["unordered"].add((a, b))
        result["ordered"].add((a, b, sign))
        result["opposite"].add((a, b, -sign if ordinary else sign))
        result["signed"].add((a, b, d))
        result["reflected"].add((a, b, -d if ordinary else d))
    return result


@dataclass(slots=True)
class Cell:
    """The product of the margins counts agreements across all possible pairings."""

    n: int = 0
    observed: int = 0
    any_hit: int = 0
    left: Counter[Term] = field(default_factory=Counter)
    right: Counter[Term] = field(default_factory=Counter)

    def include(self, x: set[Term], y: set[Term]) -> None:
        """Store a term at most once within each introduction."""
        common = len(x & y)
        self.observed += common
        self.any_hit += common > 0
        self.n += 1
        self.left.update(x)
        self.right.update(y)

    def alternate(self) -> float:
        """Give every true question the mean over its other possible counterparts."""
        if self.n <= 1:
            raise ValueError("No other pairing within this cell")
        total = sum(n * self.right[k] for k, n in self.left.items())
        return (total - self.observed) / (self.n - 1)


@dataclass(slots=True)
class Totals:
    """Separate all questions from the subset that has a comparable alternative."""

    n: int = 0
    singleton: int = 0
    eligible: int = 0
    both_visible: int = 0
    any_hit: int = 0
    observations: int = 0
    expected: float = 0
    excess: float = 0

    def add(self, group: Cell) -> None:
        """Remove singletons from both the observation and the expectation."""
        self.n += group.n
        if group.n == 1:
            self.singleton += 1
            return
        self.eligible += group.n
        self.observations += group.observed
        self.any_hit += group.any_hit
        self.expected += group.alternate()
        self.excess = self.observations - self.expected


type Bins = defaultdict[tuple[str, str, int, int, str], Cell]
type Summary = defaultdict[tuple[str, str, str], Totals]


def assign(bins: Bins, cohort: str, x: Sets, y: Sets) -> None:
    """Block by both counts, then separately compare all cases in the cohort."""
    for label, m, n in (("counts", len(x["word"]), len(y["word"])), ("cohort", -1, -1)):
        for rule in RULES:
            bins[(cohort, label, m, n, rule)].include(x[rule], y[rule])


def accumulate(bins: Bins) -> Summary:
    """Use equal weight per question even across contexts of very different sizes."""
    results: Summary = defaultdict(Totals)
    for (cohort, control, m, n, rule), cell in bins.items():
        record = results[(cohort, control, rule)]
        record.add(cell)
        if control == "counts" and m > 0 and n > 0 and cell.n > 1:
            record.both_visible += cell.n
    return results


class Scorer:
    """Each paragraph enters twice, for the entire vocabulary and for the masked one."""

    def __init__(self, folder: Path) -> None:
        """Read the original answers only after the disjoint choice files exist."""
        compare.check(folder, "disjoint")
        self.folder = folder
        self.en = disjoint.read(folder, "en")
        self.simple = disjoint.read(folder, "simple")
        self.labels = ledger.labels(folder / "key" / "simple")
        self.pairs = score.pairs(folder)

    def summarize(self, mode: str, table: str) -> Summary:
        """Count all possible shared terms including the most common ones."""
        code = disjoint.Code(
            self.folder / "restricted" / table,
            self.folder / "disjoint" / f"{mode}.{table}.support",
        )
        bins: Bins = defaultdict(Cell)
        observed: Counter[str] = Counter()
        for j, row in self.simple.items():
            left = disjoint.shown(self.en[self.pairs[j]], mode)
            right = disjoint.shown(row, mode)
            a = evidence(left, code.ordinary, ordinary=True)
            b = evidence(right, code.simple, ordinary=False)
            name = self.labels[j].cohort
            observed[name] += bool(a["word"] and b["word"])
            assign(bins, name, a, b)
        result = accumulate(bins)
        for (label, control, _), t in result.items():
            if control == "cohort":
                t.both_visible = observed[label]
            t.expected = round(t.expected, 8)
            t.excess = round(t.excess, 8)
        return result


def run(part: str, work: Path = prepare.WORK) -> None:
    """Compare actual and unrelated piles with and without count stratification."""
    folder = work / part
    scorer = Scorer(folder)
    with (folder / "coincidence.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            ["projection", "table", "cohort", "control", "rule", *asdict(Totals())]
        )
        for mode, table in itertools.product(("visible", "hidden"), disjoint.TABLES):
            for key, row in sorted(scorer.summarize(mode, table).items()):
                w.writerow([mode, table, *key, *asdict(row).values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS[1:])
    run(parser.parse_args().part)
