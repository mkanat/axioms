"""Validate and summarize paired graph construction trials."""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval
from ai.inference.experiments.algorithms.compiler.build.run import (
    BLOCKS,
    CASES,
    HUB_BLOCKS,
    HUB_METHODS,
    METHODS,
)

# Entities, decisions, pairs, groups, distinct directed edges.
COUNTS = {
    "words": (6119, 34691, 30206, 27161, 31646),
    "copies": (1003516, 5689324, 4953784, 4454404, 5189944),
    "connected": (1000001, 1999997, 1999998, 1749999, 1749998),
    "hub": (1000001, 999999, 1000000, 1000000, 999999),
}


def analyze(path: Path, *, hub: bool = False) -> None:
    """Reject malformed blocks and print medians with paired time comparisons."""
    cases = ("hub",) if hub else CASES
    methods = HUB_METHODS if hub else METHODS
    nblocks = HUB_BLOCKS if hub else BLOCKS
    outputs: dict[str, str] = {}
    blocks: dict[tuple[int, str, str], tuple[int, ...]] = {}
    with path.open(encoding="utf-8", newline="") as file:
        for n, (block, order, case, method, *row) in enumerate(
            list(csv.reader(file))[1:]
        ):
            k = int(block), case, method
            values = tuple(map(int, row))
            if k in blocks or case not in cases or method not in methods:
                raise ValueError(k)
            if (
                divmod(n, len(cases) * len(methods)) != (k[0], int(order))
                or values[:5] != COUNTS[case]
                or outputs.setdefault(case, row[-1]) != row[-1]
            ):
                raise ValueError(k)
            blocks[k] = values[5:-1]
    if len(blocks) != len(cases) * len(methods) * nblocks:
        raise ValueError("Incomplete study")
    print("Case, method, pair build ms, total build ms, max peak MiB, payload MB")
    # Three pairwise contrasts for four inputs plus one hub follow-up.
    family = len(CASES) * len(list(combinations(METHODS, 2))) + 1
    contrasts = list(combinations(methods, 2))
    for case in cases:
        for m in methods:
            rows = [blocks[(i, case, m)] for i in range(nblocks)]
            print(
                case,
                m,
                *(median(row[j] for row in rows) / 1e6 for j in (1, 2)),
                max(row[3] for row in rows) / 1024,
                rows[0][0] / 1e6,
            )
        for a, b in contrasts:
            ratios = [
                blocks[(i, case, a)][2] / blocks[(i, case, b)][2]
                for i in range(nblocks)
            ]
            print(
                case,
                a,
                b,
                median(ratios),
                interval(ratios, family),
                sum(r < 1 for r in ratios),
            )


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    analyze(folder / "results.csv")
    analyze(folder / "hub.csv", hub=True)
