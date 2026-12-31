"""Trace every exact six-position continuation to its earlier witnesses."""

from __future__ import annotations

import argparse
import json
from array import array
from collections import defaultdict
from itertools import groupby
from operator import attrgetter
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import END, WORK, paragraphs
from ai.training.passages.scale.steps.run import WIDTH, visible

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.passages.scale.steps.report import Record


def contains(index: Index, query: list[str]) -> bool:
    """Check all positions in one training paragraph, including a possible end."""
    if len(query) < 4 or END in query[:-1]:
        raise ValueError("Require a single long span")
    sequence = [0 if token == END else index.ids.get(token, -1) for token in query]
    if min(sequence) < 0:
        return False
    words = array("I", sequence)
    offset, positions = min(
        (
            (j, index.witnesses(sequence[j : j + 3], 3))
            for j in range(len(sequence) - 2)
            if sequence[j + 2]
        ),
        key=lambda item: len(item[1]),
    )
    for pos in positions:
        start = pos - 2 - offset
        if start >= 2 and index.text[start : start + len(words)] == words:
            return True
    return False


def find(earlier: dict[int, list[str]], target: list[str]) -> int:
    """Return the first visible row containing the sequence, or -1."""
    for i, words in earlier.items():
        for j, word in enumerate(words):
            if word == target[0] and words[j : j + len(target)] == target:
                return i
    return -1


def trace(root: Path, split: str) -> None:
    """Test overlap after construction. Retain no original text in the table."""
    work = WORK / root.name / split
    index = Index(root / "index")
    hits: dict[int, list[str]] = defaultdict(list)
    with (work / "steps.jsonl").open(encoding="utf-8") as saved:
        for line in saved:
            trial: Record = json.loads(line)
            if len(trial[7]) == WIDTH and trial[4] == trial[7]:
                hits[trial[1]].append(trial[2])
    with (work / "matches.tsv").open("w", encoding="utf-8") as output:
        print(
            "doc",
            "row",
            "rules",
            "earlier",
            "earlier_with_origins",
            "train",
            "train_with_origins",
            sep="\t",
            file=output,
        )
        for doc, group in groupby(paragraphs(root, split), key=attrgetter("doc")):
            earlier: dict[int, list[str]] = {}
            for row in group:
                if row.i in hits and row.cut is not None:
                    target = [*row.words, END][row.cut : row.cut + WIDTH]
                    query = row.words[max(0, row.cut - 2) : row.cut] + target
                    print(
                        doc,
                        row.i,
                        ",".join(hits.pop(row.i)),
                        find(earlier, target),
                        find(earlier, query),
                        int(contains(index, target)),
                        int(contains(index, query)),
                        sep="\t",
                        file=output,
                    )
                earlier[row.i] = visible(row)
    if hits:
        raise ValueError("Missing scored trials")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    trace(ROOT / args.corpus, args.split)
