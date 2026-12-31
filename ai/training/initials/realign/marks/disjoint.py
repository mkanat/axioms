"""Rebuild omission sets without using a target article or abbreviated spelling."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.collect import sign
from ai.training.initials.controls import marked
from ai.training.initials.realign.grid import Grid, base
from ai.training.initials.realign.learn import inputs
from ai.training.initials.realign.marks.assign import METHODS
from ai.training.initials.realign.marks.interior import ORDER
from ai.training.initials.realign.paths import TRAIN, Uses, portion
from ai.training.initials.realign.predict import side
from ai.training.initials.score import Comparison

if TYPE_CHECKING:
    from ai.training.initials.realign.grid import Rows
    from ai.training.initials.realign.learn import Input
    from ai.training.initials.realign.marks.assign import Marks
    from ai.training.initials.realign.marks.interior import Predictions


OPPOSITE = {"a0": "b1", "b0": "a1", "a1": "b0", "b1": "a0"}
CONTROLS = ("near", "keep", "single")


def group(short: str, fold: int) -> str:
    """Keep both the spelling and the article partitions intact."""
    return side(short) + str(fold // 2)


def source(item: Input) -> tuple[str, int]:
    """Locate the training bank within a source."""
    fold = int(item.group)
    return group(item.short, fold), fold % 2


def prepare() -> tuple[
    dict[str, Uses], dict[tuple[str, int], Grid], dict[tuple[str, int], set[str]]
]:
    """Use singletons to learn within-source positions and omissions."""
    pooled: dict[str, Uses] = defaultdict(Uses)
    local: dict[tuple[str, int], Uses] = defaultdict(Uses)
    for item in inputs():
        if len(item.options) == 1:
            section = source(item)
            pooled[section[0]].add(item.prior, item.options[0])
            local[section].add(item.prior, item.options[0])
    skips = {g: v.markers() for g, v in local.items()}
    rows: dict[tuple[str, int], Rows] = defaultdict(Counter)
    for item in inputs():
        if len(item.options) == 1:
            section = source(item)
            key = marked(item.prior, skips[section])
            rows[section][(key, item.options[0])] += 1
    print("bank singleton_rows omission_signs")
    for section, column in sorted(rows.items()):
        print(section, column.total(), len(skips[section]))
    return pooled, {g: Grid(c) for g, c in rows.items()}, skips


def train() -> dict[str, Marks]:
    """Choose ambiguous positions once each and recount on each source."""
    pooled, columns, marks = prepare()
    simple = {g: c.markers() for g, c in pooled.items()}
    counts = {(g, k): Uses() for g in OPPOSITE for k in METHODS}
    for (g, _), usage in counts.items():
        usage.taken.update(pooled[g].taken)
        usage.omitted.update(pooled[g].omitted)
    for item in inputs():
        if len(item.options) == 1:
            continue
        g, own = source(item)
        other = (g, 1 - own)
        positions = base(item.prior, item.options, simple[g])
        positions["cross"] = columns[other].decide(
            marked(item.prior, marks[other]), item.options
        )
        for k in METHODS:
            counts[(g, k)].add(item.prior, positions[k])
    result = {g: {k: counts[(g, k)].markers() for k in METHODS} for g in OPPOSITE}
    print("training_group sign_counts", *METHODS, "single")
    for g, table in result.items():
        table["single"] = simple[g]
        print(g, *(sum(sign(w) != "." for w in col) for col in table.values()))
    return result


class Omission:
    """Keep exact contingency counts and the effects of repeated words and pages."""

    def __init__(self) -> None:
        """Leave unchanged trials out of the page and spelling comparisons only."""
        self.n = 0
        self.gaps = 0
        self.yes: Counter[str] = Counter()
        self.correct: Counter[str] = Counter()
        self.hit: Counter[str] = Counter()
        self.versus: dict[tuple[str, str], Comparison] = defaultdict(Comparison)

    def add(self, page: str, w: str, answers: Predictions, actual: str) -> None:
        """Use the apparent letter contribution in an unambiguous alignment."""
        self.n += 1
        self.gaps += actual == "0"
        for k, m in answers.items():
            self.yes[k] += m
            self.correct[k] += m == (actual == "0")
            self.hit[k] += m and actual == "0"
        for k in CONTROLS:
            if answers["cross"] != answers[k]:
                new, old = ("0", "1") if answers["cross"] else ("1", "0")
                self.versus[(k, "word")].add(w, new, old, actual)
                self.versus[(k, "page")].add(page, new, old, actual)


def inspect(tables: dict[str, Marks]) -> dict[str, Omission]:
    """Observe each interior position only against the source with both exclusions."""
    groups: dict[str, Omission] = defaultdict(Omission)
    seen: set[tuple[str, str]] = set()
    unique = 0
    with TRAIN.open(encoding="utf-8") as file:
        for line in file:
            fold, page, _, _, p, short, bits = line.split("\t")
            if " " in bits:
                continue
            unique += 1
            if int(fold) != portion(page):
                raise ValueError("Wrong article group")
            source_id = OPPOSITE[group(short, int(fold))]
            table = tables[source_id]
            mask = bits.rstrip("\n")
            for w, b in zip(p.split()[1 - len(mask) : -1], mask[1:-1], strict=True):
                if sign(w) == ".":
                    continue
                yes = {k: w in words for k, words in table.items()}
                yes["lower"] = sign(w) == "l"
                groups[source_id].add(page, w, yes, b)
                groups["all"].add(page, w, yes, b)
                if (w, short) not in seen:
                    seen.add((w, short))
                    groups["once"].add(page, w, yes, b)
    if unique != 1137868:
        raise ValueError("Incomplete unique alignments")
    return groups


def report(groups: dict[str, Omission]) -> None:
    """Show group sizes and net gains after dropping any one changed unit."""
    print("source n omitted method right predicted_omitted true_omissions")
    for name, counts in sorted(groups.items()):
        for k in ORDER:
            print(
                name,
                counts.n,
                counts.gaps,
                k,
                counts.correct[k],
                counts.yes[k],
                counts.hit[k],
            )
    print(
        "source cross_vs unit changed gain loss net units+ tied_changed_units units- min_without_one max_without_one"
    )
    for name, counts in sorted(groups.items()):
        for (k, u), difference in sorted(counts.versus.items()):
            print(name, k, u, *difference.totals())


if __name__ == "__main__":
    report(inspect(train()))
