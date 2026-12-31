"""Check literal continuations away from paragraph ends and copied windows."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import WORK, paragraphs
from ai.training.passages.scale.steps.report import HORIZONS, Score

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.passages.scale.steps.report import Record


def windows(root: Path, split: str) -> dict[int, bool]:
    """Mark a centered span of sixteen tokens only after generation."""
    index = Index(root / "index")
    available: dict[int, bool] = {}
    for row in paragraphs(root, split):
        cut = row.cut
        if cut is None or cut < 8 or cut + 8 > len(row.words):
            continue
        if not all(w.isalpha() for w in row.words[cut - 2 : cut + 1]):
            continue
        span = index.encode(row.words[cut - 8 : cut + 8])
        available[row.i] = not index.contains(span)
    return available


def summarize(root: Path, split: str) -> None:
    """Retain alphabetic left origins and targets with no exact window in training."""
    work = WORK / root.name / split
    allowed = windows(root, split)
    scores: dict[tuple[int, str], Score] = defaultdict(Score)
    removed: Counter[int] = Counter()
    with (work / "steps.jsonl").open(encoding="utf-8") as source:
        for line in source:
            record: Record = json.loads(line)
            i, rule, reference = record[1], record[2], record[7]
            if i not in allowed:
                continue
            for h in HORIZONS:
                if not all(token.isalpha() for token in reference[:h]):
                    continue
                if allowed[i]:
                    scores[(h, rule)].add(record, h)
                elif rule == "train":
                    removed[h] += 1
    with (work / "interior.tsv").open("w", encoding="utf-8") as output:
        print(
            "positions",
            "rule",
            "removed",
            "n",
            "exact",
            "weighted",
            "macro_pp",
            "up",
            "equal",
            "down",
            sep="\t",
            file=output,
        )
        for (h, rule), score in sorted(scores.items()):
            print(
                h,
                rule,
                removed[h],
                *score.results(scores[(h, "train")]),
                sep="\t",
                file=output,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split)
