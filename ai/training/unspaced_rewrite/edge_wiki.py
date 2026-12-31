"""Check the fixed ending rule on a third source with its own training rows."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.unspaced_rewrite import edge_books, edge_right, edges
from ai.training.unspaced_rewrite.edge_scores import evaluate
from ai.training.unspaced_rewrite.learn import WORK, Source, digest

if TYPE_CHECKING:
    from ai.training.unspaced_rewrite.cuts import Divisions

PART = "edge_wiki"
SOURCE = Source("inferred", PART)
TABLE = WORK / PART / "decisions.tsv"


def freeze() -> None:
    """Write all decisions using the entire inferred training stream."""
    evidence, proposals = edge_books.frequency(SOURCE)
    same = edges.filter_cuts(evidence, proposals)["same"]
    amounts = evidence.whole
    goal = sum(amounts[w] for w in same)
    kept, limit = edge_right.choose(evidence, proposals, goal)
    with TABLE.open("w", encoding="ascii") as out:
        for w, i in sorted(proposals.items()):
            print(w, i, int(w in same), int(w in kept), sep="\t", file=out)
    print("Goal, selected, limit", goal, sum(amounts[w] for w in kept), limit)
    print(TABLE, digest(TABLE))


def score(panel: str) -> None:
    """Inspect each article in addition to reporting the pooled score."""
    rules: dict[str, Divisions] = {"initial": {}, "all": {}, "same": {}, "right": {}}
    with TABLE.open(encoding="ascii") as rows:
        for line in rows:
            word, i, same, right = line.split()
            rules["all"][word] = int(i)
            if int(same):
                rules["same"][word] = int(i)
            if int(right):
                rules["right"][word] = int(i)
    evaluate(PART, panel, rules, ROOT / "wiki" / f"{panel}.ids")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["freeze", "dev", "test"])
    args = parser.parse_args()
    if args.step == "freeze":
        freeze()
    else:
        score(args.step)
