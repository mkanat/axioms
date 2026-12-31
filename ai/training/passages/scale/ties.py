"""Test when to let local evidence decide an equal-strength comparison."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.history import Histories, keys
from ai.training.passages.scale.prepare import END, WORK, paragraphs
from ai.training.passages.scale.report import Differences, display
from ai.training.passages.scale.run import METHODS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.passages.run import Frame
    from ai.training.passages.scale.history import Visible

type Trial = tuple[str, int, str]
type Panel = tuple[str, str, str]
type Scores = dict[str, Counter[int]]
VARIANTS = ("train", "document", "one_mass", "two_rows", "both")


@dataclass(frozen=True)
class Support:
    """Properties of the strongest occupied document positions."""

    strength: tuple[int, int]
    one_mass: bool
    two_rows: bool


def inspect(data: Visible, query: Frame, i: int) -> Support:
    """Two most recent contributing rows per projection suffice for this test."""
    match, _ = data.align(query, i)
    rows: set[int] = set()
    for key in keys(query, prefix=data.any_mass):
        strength = (key[0].bit_count(), (key[0] & 6).bit_count())
        if strength == match.strength and key in data.views:
            rows.update(j for j, _ in data.views[key].recent)
    return Support(match.strength, len(match.counts) == 1, len(rows) >= 2)


def support_for(root: Path, split: str) -> Iterator[tuple[Trial, Support]]:
    """Compute tie decisions before consulting any saved scores."""
    for doc, group in groupby(paragraphs(root, split), key=lambda row: row.doc):
        block = list(group)
        sources = [Histories(block, any_mass=flag).document for flag in (False, True)]
        for row in block:
            for task, (flag, query) in row.requests():
                yield (doc, row.i, task), inspect(sources[int(flag)], query, row.i)
            for data in sources:
                words = [*row.words, END] if data.any_mass else row.words.copy()
                mask = row.cut if data.any_mass else row.blank
                if mask is not None:
                    words[mask] = ""
                data.add(words, row.i)


def alternatives(
    support: Support, training: tuple[int, int], train: int, document: int
) -> tuple[int, ...]:
    """Change equal-strength decisions only. Codes preserve the original ties."""
    equal = support.strength == training
    one, two = support.one_mass, support.two_rows
    return (
        train,
        document,
        *(
            document if allowed or not equal else train
            for allowed in (one, two, one and two)
        ),
    )


def earned(table: Scores) -> dict[str, Fraction]:
    """Return total fractional top-choice credit per document."""
    return {
        doc: sum((Fraction(n, k) for k, n in counts.items() if k > 0), Fraction())
        for doc, counts in table.items()
    }


def score_rows(root: Path, split: str) -> Iterator[tuple[Panel, str, int, int]]:
    """Compare the fixed tie policies at full training size."""
    work = WORK / root.name / split
    full = str((root / "index/positions").stat().st_size // 4)
    support = dict(support_for(root, split))
    with (work / "scores.tsv").open(encoding="utf-8") as source:
        if tuple(next(source).split()[16:]) != METHODS:
            raise ValueError("Unexpected score columns")
        for line in source:
            row = line.split()
            task, tokens, doc, i = row[:4]
            if tokens != full:
                continue
            check = support.pop((doc, int(i), task))
            if check.strength != (int(row[13]), int(row[14])):
                raise ValueError("Changed document evidence")
            document = int(row[19])
            group = (
                "repeat" if row[8] == "1" else "alternative" if row[7] == "1" else "new"
            )
            picks = alternatives(
                check, (int(row[11]), int(row[12])), int(row[16]), document
            )
            for method, code in zip(VARIANTS, picks, strict=True):
                for label in ("all", group):
                    yield (task, label, method), doc, code, document
    if support:
        raise ValueError("Missing full-scale trials")


def summarize(root: Path, split: str) -> None:
    """Aggregate paired scores against Document."""
    work = WORK / root.name / split
    scores: dict[Panel, Scores] = defaultdict(lambda: defaultdict(Counter[int]))
    changes: dict[Panel, Differences] = defaultdict(Differences)
    for key, doc, code, document in score_rows(root, split):
        scores[key][doc][code] += 1
        changes[key].add(document, code)
    with (work / "ties.tsv").open("w", encoding="utf-8") as output:
        print(
            "task",
            "group",
            "method",
            "n",
            "credit",
            "difference",
            "gains",
            "losses",
            "macro_pp",
            "up",
            "equal",
            "down",
            sep="\t",
            file=output,
        )
        for key, table in sorted(scores.items()):
            task, label, _ = key
            original = earned(scores[(task, label, "document")])
            result = earned(table)
            delta = [result[d] - original[d] for d in table]
            rates = [
                value / counts.total()
                for value, counts in zip(delta, table.values(), strict=True)
            ]
            diff = changes[key]
            print(
                *key,
                sum(c.total() for c in table.values()),
                display(sum(result.values(), Fraction())),
                display(sum(delta, Fraction())),
                diff.gains,
                diff.losses,
                display(100 * sum(rates, Fraction()) / len(table)),
                sum(x > 0 for x in delta),
                sum(x == 0 for x in delta),
                sum(x < 0 for x in delta),
                sep="\t",
                file=output,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split)
