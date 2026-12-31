"""Hold both origins and the number of queried sets fixed as the size changes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations, islice
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.collections.run import GROUP, LINK
from ai.training.prose.overlap.depth.report import cells
from ai.training.prose.overlap.depth.run import layout
from ai.training.prose.overlap.pairs.audit import read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

NAMES = ("three", "four_a", "four_b", "four_c", "five", "four_all", "six")


class Masks:
    """Keep the first proposed Mass and the selected origin in every question."""

    def __init__(self, n: int, origin: int) -> None:
        """Derive all balanced quartets by exhaustive position selection."""
        shapes = [s for k in range(3, 7) for s in layout(n, k)]
        self.bits = {q: 1 << i for i, q in enumerate(shapes)}
        self.anchor = origin
        choices = tuple(i for i in range(5) if i != origin)
        singles, pairs, triples, whole = (
            tuple(combinations(choices, m)) for m in range(1, 5)
        )
        groups = [
            g
            for g in combinations(pairs, 4)
            if all(i == 2 for i in Counter(x for pair in g for x in pair).values())
        ]
        if len(groups) != 3:
            raise ValueError("Expected three balanced choices")
        # Label them by the disjoint pairs omitted in the plan's order.
        groups.sort(reverse=True)
        self.masks = tuple(
            sum(self.bit(origin, extra) for extra in group)
            for group in (singles, *groups, triples, pairs, whole)
        )
        if tuple(m.bit_count() for m in self.masks) != (4, 4, 4, 4, 4, 6, 1):
            raise ValueError("Invalid set multiplicities")
        self.tight = self.bits[(3, 4, 5)]

    def bit(self, i: int, others: tuple[int, ...]) -> int:
        """Recover the existing query with all positions in their original order."""
        return self.bits[tuple(sorted((i, *others, 5)))]

    def marks(self, cell: int) -> tuple[int, ...]:
        """Count support from the chosen sets, retaining position multiplicity."""
        return tuple((mask & cell).bit_count() for mask in self.masks)


class Orders:
    """Share credit among the highest scoring orders for each opening."""

    def __init__(self) -> None:
        """Keep openings, choice counts and all-tie credit."""
        self.n = self.total = 0
        self.neutral = 0.0
        self.points = [0.0] * len(NAMES)

    def add(self, rows: list[tuple[int, ...]]) -> None:
        """Count a shared top choice as the reciprocal of the number tied."""
        self.n += 1
        self.total += len(rows)
        self.neutral += 1 / len(rows)
        for i, values in enumerate(zip(*rows, strict=True)):
            if max(values) == values[0]:
                self.points[i] += 1 / values.count(values[0])

    def show(self, panel: str) -> None:
        """Report the mean credit at each fixed choice size."""
        print(
            panel,
            self.n,
            self.total,
            *(f"{x / self.n:.8f}" for x in (self.neutral, *self.points)),
        )


class Winners:
    """Compare intact replies under the two assignments of their openings."""

    def __init__(self) -> None:
        """Keep all ties visible."""
        self.n = 0
        self.wins = [0] * len(NAMES)
        self.losses = [0] * len(NAMES)

    def add(self, rows: list[tuple[int, ...]]) -> None:
        """Pool both placements, respecting the recorded assignment order."""
        self.n += 1
        for i, (aa, bb, ab, ba) in enumerate(zip(*rows, strict=True)):
            self.wins[i] += aa + bb > ab + ba
            self.losses[i] += aa + bb < ab + ba

    def show(self, panel: str) -> None:
        """Report counts and the corresponding half-tie credit separately."""
        print(
            panel,
            self.n,
            *(
                f"{w}/{self.n - w - loss}/{loss}"
                for w, loss in zip(self.wins, self.losses, strict=True)
            ),
        )
        print(
            panel + "_mean",
            self.n,
            *(
                f"{(self.n + w - loss) / (2 * self.n):.8f}"
                for w, loss in zip(self.wins, self.losses, strict=True)
            ),
        )


def orders(source: Path, work: Path) -> None:
    """Retain the two fixed ends when testing the interior arrangements."""
    tests = Masks(6, 0)
    data = cells(source, work, 6)
    results: dict[str, Orders] = defaultdict(Orders)
    for _, _, alpha, n in read(GROUP, source / "groups"):
        rows = [tests.marks(row) for row in islice(data, n)]
        if len(rows) != n or n < 2 or rows[0][-1]:
            raise ValueError("Unexpected interior order group")
        results["all"].add(rows)
        if alpha:
            results["alpha"].add(rows)
        for index, total, panel in ((0, 4, "after_three"), (5, 6, "after_four")):
            if rows[0][index] == total:
                complete = [row for row in rows if row[index] == total]
                if len(complete) >= 2:
                    results[panel].add(complete)
    if next(data, None) is not None:
        raise ValueError("Unexpected order records")
    print("panel n orders neutral", *NAMES)
    for name, counts in sorted(results.items()):
        counts.show(name)


def panels(tests: Masks, common: int, *, sparse: int, lexical: int) -> Iterator[str]:
    """Select exchange panels symmetrically, independent of the outcome."""
    yield "all"
    if sparse:
        yield "sparse"
    if lexical:
        yield "lexical"
        if common & tests.tight:
            yield "lexical_tight"
    for i, name in ((0, "after_three"), (5, "after_four")):
        if common & tests.masks[i] == tests.masks[i]:
            yield name


def exchanges(source: Path, work: Path) -> None:
    """Keep the nearest differing visible origin in every tested set."""
    tests = {k: Masks(10, 4 - k) for k in range(1, 5)}
    data = cells(source, work, 10)
    results: dict[str, Winners] = defaultdict(Winners)
    for k, _, _, sparse, lexical, _ in read(LINK, source / "links"):
        row = list(islice(data, 4))
        common = row[0] & row[1] & row[2] & row[3]
        marks = [tests[k].marks(item) for item in row]
        for label in panels(tests[k], common, sparse=sparse, lexical=lexical):
            results[f"{k}_{label}"].add(marks)
    if next(data, None) is not None:
        raise ValueError("Unexpected exchange records")
    print("shared_panel n", *NAMES)
    for name, counts in sorted(results.items()):
        counts.show(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    base = root / "prose" / "overlap"
    original = base / "collections" / args.split
    observed = base / "depth" / args.split
    orders(original, observed)
    exchanges(original, observed)
