"""Aggregate exact tied credits, differences and document-level sensitivity."""

from __future__ import annotations

import argparse
import operator
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.passages.scale.prepare import WORK
from ai.training.passages.scale.run import METHODS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Panel = tuple[str, int]
type Key = tuple[str, int, str]
MAIN = ["document", "agreement"]


def display(value: Fraction) -> str:
    """Round only at output."""
    return f"{float(value):.6f}"


def labels(row: list[str]) -> Iterator[str]:
    """Use outcome-dependent groups only to decompose already scored choices."""
    _, _, _, _, kind, frequency, seen, slot, repeated, offered, local = row[:11]
    yield "all"
    yield kind
    yield "seen" if int(seen) else "first"
    if repeated == "1":
        yield "repeat"
    else:
        yield "no_repeat"
        yield "alternative" if slot == "1" else "new"
    if frequency == "0":
        yield "unseen"
        if int(seen):
            yield "unseen_visible"
    else:
        yield "rare" if int(frequency) <= 10 else "common"
    yield f"candidate_{offered}{local}"
    yield row[15]
    yield "attempt" if int(row[16]) else "abstain"


@dataclass
class Results:
    """Count each distinct denominator and include all misses in n."""

    n: int = 0
    counts: list[Counter[int]] = field(
        default_factory=lambda: [Counter() for _ in METHODS]
    )

    def add(self, codes: list[int]) -> None:
        """Count positive values as hits sharing credit that many ways."""
        self.n += 1
        for counts, code in zip(self.counts, codes, strict=True):
            counts[code] += 1

    def credits(self) -> list[Fraction]:
        """Compute exact total credit per method."""
        return [
            sum((Fraction(n, k) for k, n in counts.items() if k > 0), Fraction())
            for counts in self.counts
        ]


@dataclass
class Differences:
    """Paired changes relative to the training-only decision."""

    gains: int = 0
    losses: int = 0

    def add(self, before: int, after: int) -> None:
        """Among hits, the smaller tie earns more credit."""
        if after > 0 and (before <= 0 or after < before):
            self.gains += 1
        elif before > 0 and (after <= 0 or after > before):
            self.losses += 1


def audit(row: list[str], codes: list[int]) -> None:
    """Check invariants implied by the decision rules."""
    _, _, _, _, _, frequency, seen, slot, repeated, offered, local = row[:11]
    train, recurring, joint, doc, agreement, _, _ = codes
    if repeated > slot or (local == "1" and seen == "0"):
        raise ValueError("Inconsistent earlier visibility")
    if frequency == "0" and offered == "1":
        raise ValueError("Offered an absent training Mass")
    if offered == "0" and max(train, recurring, joint) > 0:
        raise ValueError("Scored a hit outside the training set")
    if offered == local == "0" and max(doc, agreement) > 0:
        raise ValueError("Scored a hit outside both sets")
    if row[15] != "local" and joint != agreement:
        raise ValueError("Agreement changed a choice outside its fallback condition")


def comparison(
    docs: list[Results], group: Results, method: str
) -> tuple[str | int, ...]:
    """Keep the sign of every document and remove one document at a time."""
    index = METHODS.index(method)
    delta = []
    for doc in docs:
        values = doc.credits()
        delta.append(values[index] - values[0])
    net = sum(delta, Fraction())
    rates = [d / doc.n for d, doc in zip(delta, docs, strict=True)]
    deleted = [
        (net - d) / (group.n - doc.n)
        for d, doc in zip(delta, docs, strict=True)
        if group.n > doc.n
    ] or rates
    return (
        display(100 * net / group.n),
        display(100 * sum(rates, Fraction()) / len(docs)),
        sum(x > 0 for x in delta),
        sum(x == 0 for x in delta),
        sum(x < 0 for x in delta),
        display(100 * min(deleted)),
        display(100 * max(deleted)),
    )


def summarize(work: Path) -> None:
    """Write raw credits by group and paired changes per method."""
    panels: dict[Key, Results] = defaultdict(Results)
    docs: dict[Panel, dict[str, Results]] = defaultdict(lambda: defaultdict(Results))
    differences: dict[Key, Differences] = defaultdict(Differences)
    with (work / "scores.tsv").open(encoding="utf-8") as scores:
        if tuple(next(scores).split()[16:]) != METHODS:
            raise ValueError("Wrong score columns")
        records = (line.split() for line in scores)
        lengths: set[int] = set()
        for _, group in groupby(records, key=operator.itemgetter(0, 2, 3)):
            first = None
            thresholds: set[int] = set()
            for row in group:
                task, tokens, doc = row[:3]
                panel = (task, int(tokens))
                if first is None:
                    first = row
                if row[4] != first[4] or row[6:9] != first[6:9]:
                    raise ValueError("Changed local evidence across scales")
                if int(tokens) in thresholds:
                    raise ValueError("Duplicate training cutoff")
                thresholds.add(int(tokens))
                codes = list(map(int, row[16:]))
                audit(row, codes)
                docs[panel][doc].add(codes)
                for key in labels(row):
                    panels[(*panel, key)].add(codes)
                for name in MAIN:
                    differences[(*panel, name)].add(
                        codes[0], codes[METHODS.index(name)]
                    )
            lengths.add(len(thresholds))
    if len(lengths) != 1:
        raise ValueError("Mismatched cutoffs")
    with (work / "groups.tsv").open("w", encoding="utf-8") as output:
        print("task", "tokens", "group", "n", *METHODS, sep="\t", file=output)
        for key, group_result in sorted(panels.items()):
            print(
                *key,
                group_result.n,
                *map(display, group_result.credits()),
                sep="\t",
                file=output,
            )
    with (work / "contrasts.tsv").open("w", encoding="utf-8") as output:
        print(
            "task",
            "tokens",
            "method",
            "n",
            "credit",
            "abstain",
            "ties",
            "solo",
            "gains",
            "losses",
            "trial_pp",
            "macro_pp",
            "up",
            "equal",
            "down",
            "remove_min_pp",
            "remove_max_pp",
            sep="\t",
            file=output,
        )
        for panel, by_doc in sorted(docs.items()):
            group_result = panels[(*panel, "all")]
            for name in ["train", *MAIN]:
                column = METHODS.index(name)
                counts = group_result.counts[column]
                diff = differences[(*panel, name)]
                print(
                    *panel,
                    name,
                    group_result.n,
                    display(group_result.credits()[column]),
                    counts[0],
                    group_result.n - counts[0] - counts[1] - counts[-1],
                    counts[1],
                    diff.gains,
                    diff.losses,
                    *comparison(list(by_doc.values()), group_result, name),
                    sep="\t",
                    file=output,
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(WORK / args.corpus / args.split)
