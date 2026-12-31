"""Check frozen decisions against new positions and dictionary links."""

from __future__ import annotations

import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from fractions import Fraction
from itertools import product
from typing import TYPE_CHECKING

from .observe import (
    NAMES,
    OUT,
    ROOT,
    TARGETS,
    collect,
    decisions,
    matched,
    observe,
    sign,
)

if TYPE_CHECKING:
    from .observe import Matrix

METHODS = [
    "frequency",
    "repeat",
    "vote",
    "agreeVote",
    *[NAMES[q] for q in TARGETS],
    *["proxy" + NAMES[q] for q in TARGETS],
]
type Links = list[set[int]]


def links(words: list[str]) -> tuple[Links, Links]:
    """Read unmarked English links in either direction."""
    ids = {w: i for i, w in enumerate(words)}
    syn: Links = [set() for _ in words]
    ant: Links = [set() for _ in words]
    path = ROOT / "entries/entries.sqlite"
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as db:
        for head, target, kind in db.execute("""
            SELECT head,target,kind FROM entries e JOIN relations r ON e.id=r.entry
            WHERE e.source='' AND r.source='' AND kind IN ('synonyms','antonyms')
        """):
            x = ids.get(head.casefold())
            y = ids.get(target.casefold())
            if x is not None and y is not None and x != y:
                rows = syn if kind == "synonyms" else ant
                rows[x].add(y)
                rows[y].add(x)
    return syn, ant


def predict(
    first: list[int], second: list[int], choices: list[int], frequency: int
) -> list[int]:
    """Apply all methods, using the shared choice first."""
    consistent = sum(a for a, b in zip(first, second, strict=True) if a == b)
    return [
        frequency,
        second[choices[0]],
        sign(sum(second)),
        sign(consistent),
        *[second[t] for t in TARGETS],
        *[second[q] for q in choices[1:]],
    ]


class Scores:
    """Record strict results and paired improvements against repeatability."""

    def __init__(self) -> None:
        """Start with empty per-method counts."""
        self.groups: dict[str, list[list[int]]] = defaultdict(
            lambda: [[0] * 7 for _ in METHODS]
        )

    def add(self, label: str, gold: int, predictions: list[int]) -> None:
        """Count coverage and signed changes only when the target decided."""
        if not gold:
            return
        for row, value in zip(self.groups[label], predictions, strict=True):
            row[1 - value * gold] += 1
            change = (value - predictions[1]) * gold
            if change:
                row[3 + (change < 0)] += 1
                if abs(change) == 2:
                    row[5 + (change < 0)] += 1

    def report(self) -> None:
        """Print compact audit tables."""
        print("target method win tie loss better worse flipsToWin flipsToLoss")
        for label, rows in sorted(self.groups.items()):
            for method, row in zip(METHODS, rows, strict=True):
                print(label, method, *row)


def contrast(
    scores: Scores,
    counts: list[int],
    dictionary: tuple[Links, Links],
    tables: list[Matrix],
    choices: list[list[int]],
) -> None:
    """Choose one synonym-only and one antonym-only partner per origin."""
    n = len(counts)
    for x, (s, a) in enumerate(zip(*dictionary, strict=True)):
        pairs = product(sorted(s - a), sorted(a - s))
        best = min(
            (
                (Fraction(max(counts[y], counts[z]), min(counts[y], counts[z])), y, z)
                for y, z in pairs
            ),
            default=None,
        )
        if best is None:
            continue
        ratio, y, z = best
        first, second = [decisions(t, n * x + y, n * x + z) for t in tables]
        pred = predict(first, second, choices[x], sign(counts[y] - counts[z]))
        scores.add("contrast", 1, pred)
        if ratio <= 2:
            scores.add("contrast2", 1, pred)


def main() -> None:  # ruff: ignore[too-many-locals]
    """Use the frozen evidence to check held-out decisions."""
    train = [line.split() for line in (OUT / "choices.tsv").read_text().splitlines()]
    words = [row[0] for row in train]
    n = len(words)
    counts = [int(row[1]) for row in train]
    choices = [list(map(int, row[2:])) for row in train]
    for index in range(4):
        column = [c[index] for c in choices]
        print("selected", Counter(NAMES[c] for c in column).most_common())
    tables = [
        [bytearray((OUT / f"{half}.{q}").read_bytes()) for q in range(14)]
        for half in range(2)
    ]
    (samples,) = collect(words, "test", 32)
    checked = [len(s) == 32 for s in samples]
    hold = observe(words, samples, TARGETS)
    syn, ant = links(words)
    pairs = matched(counts)[1::2]
    print(
        n,
        sum(checked),
        len(pairs),
        sum(10 * counts[z] <= 11 * counts[y] for y, z in pairs),
    )
    scores = Scores()
    tally: Counter[str] = Counter()
    for x in range(n):
        for y, z in pairs:
            if x in {y, z}:
                continue
            tally["all"] += 1
            i, j = n * x + y, n * x + z
            first, second = [decisions(t, i, j) for t in tables]
            pred = predict(first, second, choices[x], sign(counts[y] - counts[z]))
            for label, row in (("syn", syn[x]), ("ant", ant[x])):
                order = (y in row) - (z in row)
                if order:
                    scores.add(label, order, pred)
                    if 10 * counts[z] <= 11 * counts[y]:
                        scores.add(label + "10", order, pred)
            if not (checked[x] and checked[y] and checked[z]):
                continue
            tally["complete"] += 1
            gold = [sign(hold[t][i] - hold[t][j]) for t in TARGETS]
            for target, value in zip(TARGETS, gold, strict=True):
                scores.add(NAMES[target], value, pred)
            if gold[0] and gold[2]:
                tally["both"] += 1
                tally["opposed"] += int(gold[0] != gold[2])
                if pred[4] and pred[6]:
                    tally["common"] += 1
                    tally["conflict"] += int(gold[0] != gold[2])
                    scores.add("commonAt", gold[0], pred)
                    scores.add("commonFrame", gold[2], pred)
    contrast(scores, counts, (syn, ant), tables, choices)
    print(tally)
    scores.report()


if __name__ == "__main__":
    main()
