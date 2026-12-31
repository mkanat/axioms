"""Reconstruct the positions supporting a proposed passage of another edition."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import OUT, PRIMARY, source
from ai.training.editions.discover.measure import cards
from ai.training.editions.discover.measure import read as rankings

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.editions.discover.bridges import Pairs
    from ai.training.editions.discover.common import Positions, Words


def importance(a: Sequence[Words], b: Sequence[Words]) -> tuple[dict[str, int], int]:
    """Count frequency bands in which each origin remains available."""
    top = max(len(a), len(b)).bit_length()
    first = Counter(w for row in a for w in set(row))
    second = Counter(w for row in b for w in set(row))
    return {w: 1 + top - n.bit_length() for w, n in (first | second).items()}, top


class Match(NamedTuple):
    """The total, its normalizer and the ordered pairs of aligned occurrences."""

    score: int
    total: int
    path: Positions = ()


def align(x: Words, y: Words, left: list[int], right: list[int], links: Pairs) -> Match:
    """Recompute the best alignment from all prefix pairs with integer comparisons."""
    table = [[0] * (len(y) + 1)]
    for i, w in enumerate(x):
        prev = table[i]
        row = [0]
        for j, v in enumerate(y):
            best = max(prev[j + 1], row[-1])
            if w == v or (w, v) in links:
                best = max(best, prev[j] + min(left[i], right[j]))
            row.append(best)
        table.append(row)
    path = []
    i, j = len(x), len(y)
    while i and j:
        u, v = x[i - 1], y[j - 1]
        if (u == v or (u, v) in links) and table[i][j] == table[i - 1][j - 1] + min(
            left[i - 1], right[j - 1]
        ):
            path.append((i - 1, j - 1))
            i -= 1
            j -= 1
        elif table[i - 1][j] == table[i][j]:
            i -= 1
        else:
            j -= 1
    return Match(table[-1][-1], max(1, sum(left) + sum(right)), tuple(reversed(path)))


@dataclass
class Rule:
    """Reconstruct a writer from the two training texts and proposed partners."""

    name: str
    links: Pairs
    weights: dict[str, int]
    unknown: int

    def counts(self, seq: Words) -> list[int]:
        """Assign one point per available origin band, or one per word."""
        if self.name in {"order", "length", "words"}:
            return [1] * len(seq)
        return [self.weights.get(w, self.unknown) for w in seq]

    def compare(self, a: Words, b: Words) -> Match:
        """Apply the same tests without referring to other pairs or their rankings."""
        if self.name == "length":
            return Match(min(len(a), len(b)), max(1, len(a) + len(b)))
        if self.name in {"words", "narrow"}:
            score = sum(self.counts(tuple(set(a) & set(b))))
            d = sum(self.counts(tuple(set(a)))) + sum(self.counts(tuple(set(b))))
            return Match(score, max(1, d))
        y = b[::-1] if self.name in {"mirror", "reflected", "flip"} else b
        return align(a, y, self.counts(a), self.counts(y), self.links)


def partners(train: Path, dest: Path, name: str) -> Pairs:
    """Restore a proposed set of partners from the main writer."""
    if name in {"length", "words", "narrow", "literal", "mirror", "order"}:
        return set()
    if name == "flip":
        name = "gap_either"
    if name == "reflected":
        name = "edge"
    folder = dest if name == "letters" or name.endswith("_mass") else train
    return read(folder / (name + ".words"))


def display(rule: Rule, a: Words, b: Words) -> None:
    """Show each selected origin, its partner and its contribution."""
    score, den, choices = rule.compare(a, b)
    print("Match", 2 * score, "/", den)
    if rule.name in {"mirror", "reflected", "flip"}:
        b = b[::-1]
    left, right = rule.counts(a), rule.counts(b)
    for i, j in choices:
        print(i, a[i], j, b[j], min(left[i], right[j]))


def run(key: str, split: str, panel: str, method: str, row: int) -> None:
    """Print the intended address and the unique winner, if any, in a complete run."""
    root = OUT / key
    place = root / split / panel
    refs = cards(key, split, panel)
    answer = rankings(place / (method + ".ranks"), refs)
    base = importance(*source(root / "train", key))
    rule = Rule(method, partners(root / "train", place, method), *base)
    a, b = source(place, key)
    i = next(k for k, t in enumerate(refs) if t.row == row)
    print("Query", row, *a[i])
    for j in dict.fromkeys((answer[i].answer, answer[i].first)):
        if j >= 0:
            address = next(r.row for r in refs if r.right == j)
            print("Candidate", address, *b[j])
            display(rule, a[i], b[j])
    print("Ahead", answer[i].ahead, "Equal", answer[i].equal)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("row", type=int)
    parser.add_argument("--pair", default=PRIMARY)
    parser.add_argument("--panel", default="full")
    parser.add_argument("--method", default="gap_either")
    args = parser.parse_args()
    run(args.pair, args.split, args.panel, args.method, args.row)
