"""Estimate choices between pairs from individual effects with a tested partial correction."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple

from ai.inference.experiments.behavior.failed.sequences.trial import (
    exact,
    interaction,
    sign,
)

# Chosen on the 27 inference sentences, in tenths of the midpoint correction.
TENTHS = 3


class Estimate(NamedTuple):
    """The cross sum and the internal term appear separately in the midpoint rule."""

    cross: int
    internal: int

    def score(self, tenths: int = TENTHS) -> int:
        """Multiply through by ten so comparison remains exact on measured scores."""
        return 10 * self.cross - tenths * self.internal


def estimates(
    n: int, small: dict[int, int], *, adjacent: bool = True
) -> dict[int, dict[int, Estimate]]:
    """Use one- and two-word deletions only, including for the correction."""
    if any(mask.bit_count() > 2 for mask in small):
        raise ValueError("Estimates cannot use phrase observations")
    words = [1 << i for i in range(n)]
    pairs = [(a, b) for a, b in combinations(words, 2) if not adjacent or b == a << 1]
    gain = {(a, b): interaction(small, a, b) for a, b in combinations(words, 2)}
    gain.update({(j, i): v for (i, j), v in gain.items()})
    result = defaultdict[(int, dict[int, Estimate])](dict)
    for x, y in combinations(pairs, 2):
        i, j = x[0] | x[1], y[0] | y[1]
        if i & j:
            continue
        cross = sum(gain[e] for e in product(x, y))
        result[i][j] = Estimate(cross, gain[y])
        result[j][i] = Estimate(cross, gain[x])
    return dict(result)


def evaluate(
    text: str,
    row: dict[str, float],
    *,
    nonadjacent: bool,
    grid: bool,
    individual: dict[str, float] | None = None,
) -> Counter[int]:
    """Count correct judgments. Key -1 stores the number of eligible questions."""
    if individual is None:
        individual = {k: v for k, v in row.items() if int(k).bit_count() <= 2}
    small = exact(individual)
    n = len(text.split())
    adjacent = {3 << i for i in range(n - 1)}
    choices = estimates(n, small, adjacent=not nonadjacent)
    actual = exact(row)
    fractions = range(11) if grid else (0, TENTHS, 10)
    counts = Counter[int]()
    for x, options in choices.items():
        for y, z in combinations(options, 2):
            if y & z or (nonadjacent and {x, y, z} <= adjacent):
                continue
            observed = sign(interaction(actual, x, y) - interaction(actual, x, z))
            counts[-1] += 1
            for t in fractions:
                counts[t] += sign(options[y].score(t) - options[z].score(t)) == observed
    return counts


def report(
    paths: list[Path], *, nonadjacent: bool, grid: bool, source: Path | None
) -> None:
    """Count each sentence once when comparing the estimated and raw results."""
    net = Counter[str]()
    total = Counter[int]()
    for path in paths:
        records = json.loads(path.read_text(encoding="utf-8"))
        inputs = (
            None
            if source is None
            else json.loads((source / path.name).read_text(encoding="utf-8"))
        )
        scores = Counter[int]()
        for text, row in records.items():
            if len(text.split()) < 6:
                continue
            counts = evaluate(
                text,
                row,
                nonadjacent=nonadjacent,
                grid=grid,
                individual=inputs[text] if inputs is not None else None,
            )
            scores.update(counts)
            net[text] += counts[TENTHS] - counts[0]
        print(path.stem, dict(scores))
        total.update(scores)
    print("All", dict(total))
    print(
        "Sentence wins, ties, losses",
        *(sum(sign(v) == s for v in net.values()) for s in (1, 0, -1)),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument(
        "--source",
        type=Path,
        help="Read predictors from a separate individual-only model run",
    )
    parser.add_argument(
        "--grid",
        action="store_true",
        help="Check every tenth between the raw and midpoint scores",
    )
    parser.add_argument(
        "--nonadjacent",
        action="store_true",
        help="Measure only triples with at least one nonadjacent pair",
    )
    args = parser.parse_args()
    report(args.paths, nonadjacent=args.nonadjacent, grid=args.grid, source=args.source)
