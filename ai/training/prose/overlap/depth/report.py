"""Compare collections of different sizes on the exact same choices."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import islice
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.collections.run import GROUP, LINK
from ai.training.prose.overlap.depth.run import layout
from ai.training.prose.overlap.pairs.audit import read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


METRICS = ("tight", "gaps", "all", "tight_then_gap", "from_three")
ACROSS = (*METRICS, "first_tight", "first_all", "first_from_three")
type Marks = tuple[int, ...]


class Level:
    """Select the observations at one size, plus the smaller tie-breaks."""

    def __init__(self, n: int, k: int) -> None:
        """Make one mask per set of positions."""
        shapes = [s for m in range(3, 7) for s in layout(n, m)]
        self.k = k
        self.all = self.tight = self.prior = self.through_five = self.first = 0
        levels = [0] * (k - 2)
        for i, s in enumerate(shapes):
            bit = 1 << i
            tight = s[-1] - s[0] + 1 == len(s)
            if tight and len(s) <= 5:
                self.through_five |= bit
            if len(s) == k - 1:
                self.prior |= bit
            if len(s) > k:
                continue
            levels[len(s) - 3] |= bit
            if n == 10 and s[-1] == 5:
                self.first |= bit
            if len(s) == k:
                self.all |= bit
                if tight:
                    self.tight |= bit
        self.previous = levels[:-1]

    def scores(self, a: int, b: int = 0) -> Marks:
        """Encode lexicographic comparisons as base 128 with one digit per size."""

        def total(mask: int) -> int:
            return (a & mask).bit_count() + (b & mask).bit_count()

        def earlier(mask: int) -> int:
            code = 0
            for level in self.previous:
                code = code * 128 + total(level & mask)
            return code

        tight = total(self.tight)
        joint = total(self.all)
        result = (
            tight,
            joint - tight,
            joint,
            tight * 128 + joint,
            earlier(-1) * 128 + joint,
        )
        if self.first:
            first = total(self.first & self.all)
            return (
                *result,
                total(self.first & self.tight),
                first,
                earlier(self.first) * 128 + first,
            )
        return result


def cells(source: Path, work: Path, n: int) -> Iterator[int]:
    """Attach size-three bits to the larger sets in lexicographic order."""
    name = "orders" if n == 6 else "cross"
    triples = Struct("<I" if n == 6 else "<Q")
    width = sum(len(layout(n, k)) for k in (4, 5, 6))
    skip = len(layout(n, 3))
    for (low,), starts in zip(
        read(triples, source / (name + ".cells")),
        read(Struct(f"<{width}I"), work / name),
        strict=True,
    ):
        yield low | sum(1 << (skip + i) for i, p in enumerate(starts) if p)


class Credit:
    """Share a point equally among each set of top-ranked alternatives."""

    def __init__(self) -> None:
        """Retain the number of cases and support failures."""
        self.count = self.total = self.actual = self.only = self.others = 0
        self.neutral = 0.0
        self.points = [0.0] * len(METRICS)
        self.gained = self.lost = 0

    def add(self, level: Level, scores: list[Marks]) -> None:
        """Use all methods on one common surviving group of candidates."""
        self.count += 1
        self.total += len(scores)
        self.neutral += 1 / len(scores)
        count = level.all.bit_count()
        actual = scores[0][2] == count
        supported = sum(row[2] == count for row in scores)
        self.actual += actual
        self.only += actual and supported == 1
        self.others += supported - actual
        points = []
        for i, values in enumerate(zip(*scores, strict=True)):
            best = max(values)
            point = 1 / values.count(best) if values[0] == best else 0.0
            self.points[i] += point
            points.append(point)
        self.gained += points[2] > points[0]
        self.lost += points[2] < points[0]

    def show(self, name: str) -> None:
        """Display changes and mean agreement on this subset."""
        print(
            name,
            self.count,
            self.total,
            self.actual,
            self.only,
            self.others,
            self.gained,
            self.lost,
            *(f"{x / self.count:.8f}" for x in (self.neutral, *self.points)),
        )


def panels(
    data: list[int], level: Level, alpha: int
) -> Iterator[tuple[str, list[Marks]]]:
    """Keep the author in every conditional comparison with another candidate."""
    scores = [level.scores(c) for c in data]
    yield "all", scores
    if alpha:
        yield "alpha", scores
    seen = data[0] & level.tight
    for name, mask, required in (
        ("same", level.tight, seen),
        ("tight", level.tight, level.tight),
        ("previous", level.prior, level.prior),
        ("through5", level.through_five, level.through_five),
    ):
        if data[0] & mask == required:
            choices = [
                row for c, row in zip(data, scores, strict=True) if c & mask == required
            ]
            if len(choices) >= 2:
                yield name, choices


def orders(source: Path, work: Path) -> None:
    """Test the same alternatives at each size and check the selection control."""
    records = cells(source, work, 6)
    results: dict[str, Credit] = defaultdict(Credit)
    levels = [Level(6, k) for k in range(3, 7)]
    for _, _, alpha, n in read(GROUP, source / "groups"):
        data = list(islice(records, n))
        if len(data) != n or n < 2 or data[0] & levels[-1].all:
            raise ValueError("Expected an ambiguous group with a new original")
        for level in levels:
            for name, scores in panels(data, level, alpha):
                results[f"{level.k}_{name}"].add(level, scores)
    if next(records, None) is not None:
        raise ValueError("Unassigned orders")
    print(
        "size_panel n orders actual_full alone other_full gains losses neutral",
        *METRICS,
    )
    for name, item in sorted(results.items()):
        item.show(name)


class Decisions:
    """Retain wins, ties and losses for the two assignments."""

    def __init__(self) -> None:
        """Keep a separate comparison for each type of evidence."""
        self.count = 0
        self.wins = [0] * len(ACROSS)
        self.losses = [0] * len(ACROSS)

    def add(self, a: Marks, b: Marks) -> None:
        """Compare support after pooling both placements in each assignment."""
        self.count += 1
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            self.wins[i] += x > y
            self.losses[i] += x < y

    def show(self, name: str) -> None:
        """Display counts with ties explicitly included."""
        print(
            name,
            self.count,
            *(
                f"{w}/{self.count - w - loss}/{loss}"
                for w, loss in zip(self.wins, self.losses, strict=True)
            ),
        )


def labels(common: int, level: Level, lexical: int, sparse: int) -> Iterator[str]:
    """Select exchanges without using the direction of any difference."""
    yield "all"
    if sparse:
        yield "sparse"
    if lexical:
        yield "lexical"
        if common & level.tight == level.tight:
            yield "lexical_tight"
        if common & level.through_five == level.through_five:
            yield "lexical_through5"
    if common & level.prior == level.prior:
        yield "previous"


def exchanges(source: Path, work: Path) -> None:
    """Check placement of intact continuations and also their first positions."""
    results: dict[str, Decisions] = defaultdict(Decisions)
    levels = [Level(10, k) for k in range(3, 7)]
    assignments = cells(source, work, 10)
    for k, _, _, sparse, lexical, _ in read(LINK, source / "links"):
        aa, bb, ab, ba = islice(assignments, 4)
        common = aa & bb & ab & ba
        for level in levels:
            own = level.scores(aa, bb)
            swap = level.scores(ab, ba)
            if k >= level.k - 1 and (own[0] != swap[0] or own[5] != swap[5]):
                raise ValueError("Contiguous facts changed")
            if k == 4 and own[2] - swap[2] != own[6] - swap[6]:
                raise ValueError("Later evidence changed at four")
            for name in labels(common, level, lexical, sparse):
                results[f"{level.k}_{k}_{name}"].add(own, swap)
    if next(assignments, None) is not None:
        raise ValueError("Unassigned exchanges")
    print("size_shared_panel n", *ACROSS)
    for name, item in sorted(results.items()):
        item.show(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    base = root / "prose" / "overlap"
    observed = base / "collections" / args.split
    output = base / "depth" / args.split
    orders(observed, output)
    exchanges(observed, output)
