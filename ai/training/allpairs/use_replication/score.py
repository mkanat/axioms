"""Read projected matrices and compare uses against external sense groupings."""

from __future__ import annotations

import argparse
from itertools import combinations_with_replacement
from math import sqrt
from statistics import mean, stdev
from typing import TYPE_CHECKING, NamedTuple

from ai.training.allpairs.use_replication.panel import TEMP
from ai.training.allpairs.use_replication.queries import cases
from ai.training.allpairs.uses.matrix import overlap
from ai.training.allpairs.uses.run import redact
from ai.training.completion.index import Index
from ai.training.homographs.panel import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator

type Context = frozenset[int]
type Pair = tuple[int, int]
type Global = dict[Pair, tuple[int, int]]
type Scores = tuple[int, ...]
METHODS = ("literal", "offsets", "sets", "counts", "witness", "size", "shuffle")


def global_pairs() -> Global:
    """Read one symmetric score per pair, once even across batches."""
    pairs: Global = {}
    with (TEMP / "pairs").open(encoding="utf-8") as rows:
        for line in rows:
            x, y, n, bits = map(int, line.split())
            key = min(x, y), max(x, y)
            result = n, bits.bit_count()
            if pairs.setdefault(key, result) != result:
                raise ValueError("Unequal counts across batches")
    return pairs


class Cell(NamedTuple):
    """The requested training projections for one focus."""

    origins: int
    cues: dict[int, tuple[int, int, int]]
    joints: dict[Pair, tuple[int, int]]

    def similarities(self, index: Index, global_table: Global) -> dict[Pair, Scores]:
        """Compute the same direct comparisons as in the smaller panel."""
        scores: dict[Pair, Scores] = {}
        for x, y in combinations_with_replacement(sorted(self.cues), 2):
            a, m, u = self.cues[x]
            b, n, v = self.cues[y]
            joint, shuffle = self.joints.get((x, y), (0, 0)) if x != y else (m, u)
            count, positions = (
                global_table.get((x, y), (0, 0)) if x != y else (index.frequency(x), 1)
            )
            scores[(x, y)] = scores[(y, x)] = (
                int(x == y),
                overlap((a & b).bit_count(), a.bit_count(), b.bit_count()),
                positions,
                overlap(count, index.frequency(x), index.frequency(y)),
                overlap(joint, m, n),
                overlap(min(m, n), m, n),
                overlap(shuffle, u, v),
            )
        return scores


def cells() -> Iterator[Cell]:
    """Read projections in sample order."""
    with (TEMP / "cells").open(encoding="utf-8") as rows:
        for i, line in enumerate(rows):
            key, n = map(int, line.split())
            if key != i:
                raise ValueError("Incorrect order")
            cues: dict[int, tuple[int, int, int]] = {}
            joints: dict[Pair, tuple[int, int]] = {}
            for entry in rows:
                if not entry.strip():
                    break
                pieces = list(map(int, entry.split()))
                if len(pieces) == 4:
                    x, bits, m, u = pieces
                    cues[x] = bits, m, u
                else:
                    x, y, joint, shuffle, _ = pieces
                    joints[(x, y)] = joint, shuffle
            yield Cell(n, cues, joints)


class Question(NamedTuple):
    """Per-method decisions, with shared opportunity recorded separately."""

    votes: Scores
    shared: bool


def questions(
    contexts: list[Context], scores: dict[Pair, Scores]
) -> Iterator[Question]:
    """Each focal use has one same-sense and two other-sense choices."""

    def pair(a: Context, b: Context) -> Scores:
        if not a or not b:
            return (0,) * len(METHODS)
        return tuple(
            map(sum, zip(*(scores[(x, y)] for x in a for y in b), strict=True))
        )

    for i, anchor in enumerate(contexts):
        for j in (i ^ 2, i ^ 3):
            a, b, c = redact(anchor, contexts[i ^ 1], contexts[j])
            left, right = pair(a, b), pair(a, c)
            m, n = max(len(c), 1), max(len(b), 1)
            votes = tuple(
                (x * m > y * n) - (x * m < y * n)
                for x, y in zip(left, right, strict=True)
            )
            yield Question(votes, all(left[k] and right[k] for k in (3, 4)))


class Spelling(NamedTuple):
    """All eight ordered contrasts for one head."""

    n: int
    repeated: bool
    trials: list[Question]


def report(name: str, panel: list[Spelling], *, shared: bool = False) -> None:
    """Give each spelling equal weight and expose ties and paired changes."""
    rows = [[q.votes for q in p.trials if q.shared or not shared] for p in panel]
    rows = [row for row in rows if row]
    print(name, len(rows), sum(map(len, rows)))
    if not rows:
        return
    for i, m in enumerate(METHODS):
        score = 50 + 50 * mean(mean(v[i] for v in row) for row in rows)
        ties = 100 * mean(mean(v[i] == 0 for v in row) for row in rows)
        print(m, f"{score:.2f}", f"{ties:.2f}")
    diffs = [50 * mean(v[4] - v[3] for v in row) for row in rows]
    gains = sum(v[4] > v[3] for row in rows for v in row)
    losses = sum(v[4] < v[3] for row in rows for v in row)
    margin = 1.96 * stdev(diffs) / sqrt(len(rows)) if len(rows) > 1 else float("nan")
    print(
        "witness - counts",
        f"{mean(diffs):.2f} +/- {margin:.2f}",
        "triples",
        gains,
        losses,
        "words",
        sum(d > 0 for d in diffs),
        sum(d < 0 for d in diffs),
    )


def analyze(panel: list[Spelling]) -> None:
    """Run preselected coverage and reference restrictions."""
    report("strict", panel)
    report("both", panel, shared=True)
    report("complete", [p for p in panel if all(q.shared for q in p.trials)])
    report("unique", [p for p in panel if not p.repeated])
    for low, high in ((0, 1), (1, 100), (100, 1000), (1000, 10000), (10000, 10**10)):
        report(f"from_{low}", [p for p in panel if low <= p.n < high])


def main() -> None:
    """Keep the evaluation labels separate from the training projections."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    split = str(parser.parse_args().split)
    index = Index(ROOT / "index")
    table = global_pairs()
    results: dict[str, list[Spelling]] = {"example": [], "quotation": []}
    for case, cell in zip(cases(), cells(), strict=True):
        if case.split != split:
            continue
        contexts = case.cues(index)
        if set().union(*contexts) != cell.cues.keys():
            raise ValueError("Projection does not match cues")
        contrasts = list(questions(contexts, cell.similarities(index, table)))
        results[case.kind].append(Spelling(cell.origins, case.shared, contrasts))
    for kind, panel in results.items():
        print(split, kind)
        analyze(panel)


if __name__ == "__main__":
    main()
