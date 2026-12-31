"""Choose an ending rule from training only and inspect concentration of its gains."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.unspaced_rewrite import edge_books, edges
from ai.training.unspaced_rewrite.edge_scores import evaluate
from ai.training.unspaced_rewrite.learn import WORK, Source, digest

if TYPE_CHECKING:
    from ai.training.unspaced_rewrite.cuts import Divisions


def closest(counts: Counter[Fraction], goal: int) -> Fraction:
    """Take the nearest cumulative count, keeping ties whole and rounding down."""
    if goal < 0 or goal > counts.total():
        raise ValueError("Unreachable budget")
    previous = Fraction(-1)
    n = 0
    for ratio, amount in sorted(counts.items()):
        if ratio < 0 or amount <= 0:
            raise ValueError("Invalid ratio or count")
        if n + amount >= goal:
            return previous if 2 * (goal - n) <= amount else ratio
        n += amount
        previous = ratio
    return previous


def choose(
    evidence: edges.Evidence, cuts: Divisions, goal: int
) -> tuple[Divisions, Fraction]:
    """Prefer right pieces with fewer appearances as parts of other endings."""
    costs: Counter[Fraction] = Counter()
    ratios: dict[str, Fraction] = {}
    for w, at in cuts.items():
        right = w[at:]
        n = evidence.whole[w]
        ratios[w] = Fraction(evidence.end[right] - n, evidence.whole[right])
        costs[ratios[w]] += n
    limit = closest(costs, goal)
    return {w: i for w, i in cuts.items() if ratios[w] <= limit}, limit


def freeze(part: str) -> None:
    """Match the training volume of the combined rule without seeing any prompts."""
    rules = edge_books.read() if part == edge_books.PART else edges.read()
    counts = Counter(w for row in Source("inferred", part).rows("train") for w in row)
    goal = sum(counts[w] for w in rules["mass.same"])
    kept, limit = choose(edges.Evidence.observe(counts), rules["mass.all"], goal)
    path = WORK / part / "right.tsv"
    with path.open("w", encoding="ascii") as out:
        for w, at in sorted(kept.items()):
            print(w, at, counts[w], sep="\t", file=out)
    print("Goal, selected, limit", goal, sum(counts[w] for w in kept), limit)
    print(path, digest(path))


def read(part: str) -> tuple[Divisions, list[str]]:
    """Also return right pieces ordered by the cuts they would add in training."""
    kept: Divisions = {}
    frequency: Counter[str] = Counter()
    with (WORK / part / "right.tsv").open(encoding="ascii") as rows:
        for line in rows:
            word, split, count = line.split()
            kept[word] = int(split)
            frequency[word[int(split) :]] += int(count)
    return kept, sorted(frequency, key=lambda k: (-frequency[k], k))


def score(part: str, panel: str) -> None:
    """Keep all paragraphs and compare with leaving frequent endings unchanged."""
    kept, ranked = read(part)
    print("Most frequent right pieces in proposed training cuts", ranked[:10])
    rules: edges.Rules = {"initial": {}, "right": kept}
    for k in (1, 10):
        skip = set(ranked[:k])
        rules[f"except{k}"] = {w: i for w, i in kept.items() if w[i:] not in skip}
    ids = edge_books.INPUTS / f"{panel}.ids" if part == edge_books.PART else None
    evaluate(part, panel, rules, ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    parser.add_argument("step", choices=["freeze", "dev", "test"])
    args = parser.parse_args()
    dataset = edge_books.PART if args.books else edges.PART
    if args.step == "freeze":
        freeze(dataset)
    else:
        score(dataset, args.step)
