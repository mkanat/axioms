"""Let Agreement use local evidence only at equal or higher strength."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.passages.scale.prepare import WORK
from ai.training.passages.scale.report import Differences, display
from ai.training.passages.scale.run import METHODS

if TYPE_CHECKING:
    from pathlib import Path

type Strength = tuple[int, int]
type Decision = tuple[int, int, int, int]


def restrict(training: Strength, local: Strength, train: int, agreement: int) -> int:
    """Choose a source without regard to the signed outcomes."""
    return train if local < training else agreement


def ordering(training: Strength, local: Strength) -> str:
    """Label alignment strength from the document's perspective."""
    if local < training:
        return "weaker"
    if local == training:
        return "equal"
    return "stronger"


@dataclass
class Scores:
    """Keep four methods on identical trials, including all abstentions."""

    columns: list[Counter[int]] = field(
        default_factory=lambda: [Counter() for _ in range(4)]
    )
    changes: Differences = field(default_factory=Differences)
    n: int = 0

    def add(self, choices: Decision) -> None:
        """Retain signed sizes and count paired changes against training."""
        self.n += 1
        for table, choice in zip(self.columns, choices, strict=True):
            table[choice] += 1
        self.changes.add(choices[0], choices[3])

    def totals(self) -> list[Fraction]:
        """Assign one share to a correct member of a tie."""
        return [
            sum(
                (Fraction(n, code) for code, n in counts.items() if code > 0),
                Fraction(),
            )
            for counts in self.columns
        ]


def compare(docs: dict[str, Scores]) -> tuple[int | str, ...]:
    """Measure the restricted rule against training per document."""
    differences: list[Fraction] = []
    rates: list[Fraction] = []
    for doc in docs.values():
        original, _, _, revised = doc.totals()
        differences.append(revised - original)
        rates.append((revised - original) / doc.n)
    n = sum(d.n for d in docs.values())
    delta = sum(differences, Fraction())
    leave = [
        (delta - diff) / (n - doc.n)
        for diff, doc in zip(differences, docs.values(), strict=True)
        if doc.n < n
    ] or rates
    return (
        display(100 * delta / n),
        display(100 * sum(rates, Fraction()) / len(rates)),
        sum(x > 0 for x in rates),
        sum(x == 0 for x in rates),
        sum(x < 0 for x in rates),
        display(100 * min(leave)),
        display(100 * max(leave)),
    )


def summarize(work: Path) -> None:
    """Report every size and partition the full-scale gain by source."""
    totals: dict[tuple[str, int, str], Scores] = defaultdict(Scores)
    documents: dict[tuple[str, int], dict[str, Scores]] = defaultdict(
        lambda: defaultdict(Scores)
    )
    with (work / "scores.tsv").open(encoding="utf-8") as source:
        if tuple(next(source).split()[16:]) != METHODS:
            raise ValueError("Unexpected score columns")
        for line in source:
            row = line.split()
            task, tokens, doc = row[:3]
            panel = task, int(tokens)
            training = int(row[11]), int(row[12])
            local = int(row[13]), int(row[14])
            train, document, agreement = int(row[16]), int(row[19]), int(row[20])
            choices = (
                train,
                document,
                agreement,
                restrict(training, local, train, agreement),
            )
            overlap = "shared" if row[15] == "shared" else "disjoint"
            label = ordering(training, local) + "_" + overlap
            totals[(*panel, "all")].add(choices)
            totals[(*panel, label)].add(choices)
            documents[panel][doc].add(choices)
    write(work, totals, documents)


def write(
    work: Path,
    totals: dict[tuple[str, int, str], Scores],
    documents: dict[tuple[str, int], dict[str, Scores]],
) -> None:
    """Leave macro columns empty on component rows."""
    full = max(tokens for _, tokens in documents)
    with (work / "strength.tsv").open("w", encoding="utf-8") as output:
        print(
            "task",
            "tokens",
            "group",
            "n",
            "train",
            "document",
            "agreement",
            "restricted",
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
        for key, scores in sorted(totals.items()):
            task, size, label = key
            if size == full or label == "all":
                summary = (
                    compare(documents[(task, size)]) if label == "all" else ("",) * 7
                )
                print(
                    *key,
                    scores.n,
                    *map(display, scores.totals()),
                    scores.changes.gains,
                    scores.changes.losses,
                    *summary,
                    sep="\t",
                    file=output,
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(WORK / args.corpus / args.split)
