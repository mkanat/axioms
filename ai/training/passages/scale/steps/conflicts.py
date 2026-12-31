"""Explain which changed continuations an extra origin can free or exclude."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from itertools import groupby
from operator import attrgetter, itemgetter
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import END, WORK, paragraphs
from ai.training.passages.scale.steps.run import visible

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.passages.scale.steps.width_report import Trial

type Origins = tuple[str, ...]
type Labels = tuple[str, str]


def category(
    words: list[str], cut: int, size: int, prior: dict[Origins, set[str]]
) -> str:
    """Classify a full set of origins after scoring."""
    if cut < size:
        return "none"
    choices = prior.get(tuple(words[cut - size : cut]))
    if not choices:
        return "none"
    return "repeat" if words[cut] in choices else "changed"


def classify(root: Path, split: str) -> Iterator[tuple[int, Labels]]:
    """Rebuild all earlier continuations, leaving the six hidden positions empty."""
    for _, rows in groupby(paragraphs(root, split), key=attrgetter("doc")):
        prior: dict[Origins, set[str]] = defaultdict(set)
        for row in rows:
            if row.cut is not None:
                full = [*row.words, END]
                yield (
                    row.i,
                    (
                        category(full, row.cut, 2, prior),
                        category(full, row.cut, 3, prior),
                    ),
                )
            words = visible(row)
            for size in (2, 3):
                for j in range(size, len(words)):
                    if all(words[j - size : j + 1]):
                        prior[tuple(words[j - size : j])].add(words[j])


def decisions(work: Path) -> Iterator[tuple[int, dict[str, bool]]]:
    """Compare the first concrete choices saved at both widths."""
    with (work / "width.jsonl").open(encoding="utf-8") as source:
        stream: Iterator[Trial] = (json.loads(line) for line in source)
        for i, group in groupby(stream, key=itemgetter(1)):
            yield (
                i,
                {
                    f"{trial[2]}_{trial[3]}": trial[4][:1] == trial[6][:1]
                    for trial in group
                },
            )


def summarize(root: Path, split: str) -> None:
    """Check hard exclusions and decompose the effect of the additional origin."""
    work = WORK / root.name / split
    results: dict[Labels, Counter[str]] = defaultdict(Counter)
    for (i, labels), (j, hits) in zip(
        classify(root, split), decisions(work), strict=True
    ):
        if i != j or len(hits) != 6:
            raise ValueError("Mismatched prompts")
        for size, label in enumerate(labels, 2):
            if label == "changed" and hits[f"document_{size}"]:
                raise ValueError("Escaped a forced choice")
        if labels[0] == "changed" and hits["document_3"] and not hits["train_3"]:
            raise ValueError("No training support for changed filler")
        results[labels]["n"] += 1
        results[labels].update(hits)
    columns = (
        "n",
        "train_2",
        "train_3",
        "document_2",
        "document_3",
        "shuffled_2",
        "shuffled_3",
    )
    with (work / "conflicts.tsv").open("w", encoding="utf-8") as output:
        print("pair", "triple", *columns, sep="\t", file=output)
        for labels, counts in sorted(results.items()):
            print(*labels, *(counts[k] for k in columns), sep="\t", file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split)
