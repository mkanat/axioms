"""Check six-position recoveries against visible, hidden and training text."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from itertools import groupby
from operator import attrgetter
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import END, WORK, paragraphs
from ai.training.passages.scale.steps.repeats import contains, find
from ai.training.passages.scale.steps.run import WIDTH, visible

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.passages.scale.steps.width_report import Trial

type Key = tuple[int, int]


def recovered(work: Path) -> dict[Key, list[str]]:
    """Find exact six-position hits under either width and check the first replay."""
    hits: dict[Key, list[str]] = defaultdict(list)
    with (work / "width.jsonl").open(encoding="utf-8") as source:
        for line in source:
            trial: Trial = json.loads(line)
            if len(trial[6]) == WIDTH and trial[4][:WIDTH] == trial[6]:
                hits[(trial[1], trial[3])].append(trial[2])
    with (work / "matches.tsv").open(encoding="utf-8") as earlier:
        next(earlier)
        original = {int(v[1]): v[2] for v in (line.split() for line in earlier)}
    if {i: ",".join(rules) for (i, w), rules in hits.items() if w == 2} != original:
        raise ValueError("Changed six-position results")
    return hits


def check(root: Path, split: str) -> None:
    """Use unmasked earlier rows only as a post-scoring overlap check."""
    work = WORK / root.name / split
    hits = recovered(work)
    index = Index(root / "index")
    with (work / "sources.tsv").open("w", encoding="utf-8") as output:
        print(
            "doc",
            "row",
            "width",
            "rules",
            "letters",
            "distinct",
            "visible",
            "with_origins",
            "unmasked",
            "train",
            "train_with_origins",
            sep="\t",
            file=output,
        )
        for doc, group in groupby(paragraphs(root, split), key=attrgetter("doc")):
            before: dict[int, list[str]] = {}
            raw: dict[int, list[str]] = {}
            for row in group:
                for width in (2, 3):
                    key = (row.i, width)
                    if key not in hits or row.cut is None:
                        continue
                    target = [*row.words, END][row.cut : row.cut + WIDTH]
                    query = row.words[max(0, row.cut - width) : row.cut] + target
                    print(
                        doc,
                        row.i,
                        width,
                        ",".join(hits.pop(key)),
                        sum(w.isalpha() for w in target),
                        len(set(target)),
                        find(before, target),
                        find(before, query),
                        find(raw, target),
                        int(contains(index, target)),
                        int(contains(index, query)),
                        sep="\t",
                        file=output,
                    )
                before[row.i] = visible(row)
                raw[row.i] = [*row.words, END]
    if hits:
        raise ValueError("Missing held-out paragraph")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    check(ROOT / args.corpus, args.split)
