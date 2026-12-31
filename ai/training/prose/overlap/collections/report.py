"""Measure the ambiguity left after every proposed signed pair is witnessed."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import combinations
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.collections.run import GROUP, LINK
from ai.training.prose.overlap.pairs.audit import read

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

NAMES = ("contiguous", "one_gap", "two_gaps", "any_gap", "joint", "break_tie")
FIRST = ("first_contiguous", "first_joint")
CROSS_CELLS = Struct("<4Q")


class Layout:
    """Split the triple positions into three disjoint sets by their two gaps."""

    def __init__(self, n: int) -> None:
        """Use every triple within five steps and, for exchanges, crossing the cut."""
        self.triples = tuple(
            (a, b, c)
            for a, b, c in combinations(range(n), 3)
            if c - a <= 5 and (n == 6 or a < 5 <= c)
        )
        masks = [0, 0, 0]
        self.first = 0
        for bit, (a, b, c) in enumerate(self.triples):
            gaps = int(b > a + 1) + int(c > b + 1)
            masks[gaps] |= 1 << bit
            if n == 10 and c == 5:
                self.first |= 1 << bit
        self.tight, self.one, self.two = masks

    def scores(self, values: Iterable[int]) -> tuple[tuple[int, int], ...]:
        """Count witnessed cells. The tie-breaker orders two integers directly."""
        tight = one = two = first = immediate = 0
        for bits in values:
            tight += (bits & self.tight).bit_count()
            one += (bits & self.one).bit_count()
            two += (bits & self.two).bit_count()
            first += (bits & self.first).bit_count()
            immediate += (bits & self.first & self.tight).bit_count()
        gaps = one + two
        result = (
            (tight, 0),
            (one, 0),
            (two, 0),
            (gaps, 0),
            (tight + gaps, 0),
            (tight, gaps),
        )
        return (*result, (immediate, 0), (first, 0)) if self.first else result


INSIDE = Layout(6)
ACROSS = Layout(10)


class Orders:
    """Give the same fraction of a point to each tied order."""

    def __init__(self) -> None:
        """Count the alternatives, retaining ties and full-support failures."""
        self.count = self.choices = self.self_full = self.alone = self.others = 0
        self.gained = self.lost = 0
        self.neutral = 0.0
        self.credit = [0.0] * len(NAMES)

    def record(self, group: list[int]) -> None:
        """Compare all methods on precisely the same available choices."""
        self.count += 1
        self.choices += len(group)
        self.neutral += 1 / len(group)
        full = sum(b.bit_count() == 20 for b in group)
        actual = group[0].bit_count() == 20
        self.self_full += actual
        self.alone += actual and full == 1
        self.others += full - actual
        winners = []
        for i, values in enumerate(
            zip(*(INSIDE.scores([b]) for b in group), strict=True)
        ):
            best = max(values)
            point = 1 / values.count(best) if best == values[0] else 0.0
            winners.append(point)
            self.credit[i] += point
        self.gained += winners[4] > winners[0]
        self.lost += winners[4] < winners[0]

    def output(self, name: str) -> None:
        """Show counts, joint-versus-contiguous changes and mean agreement."""
        print(
            name,
            self.count,
            self.choices,
            self.self_full,
            self.alone,
            self.others,
            self.gained,
            self.lost,
            *(f"{x / self.count:.8f}" for x in (self.neutral, *self.credit)),
        )


def orders(work: Path) -> None:
    """Keep all orders, match contiguous evidence or demand all four witnesses."""
    panels: dict[str, Orders] = defaultdict(Orders)
    evidence = numbers(work / "orders.cells")
    start = 0
    for _, _, alpha, n in read(GROUP, work / "groups"):
        data = list(evidence[start : start + n])
        start += n
        seen = data[0] & INSIDE.tight
        same = [b for b in data if b & INSIDE.tight == seen]
        for label in ("all", "alpha") if alpha else ("all",):
            panels[label].record(data)
            if len(same) >= 2:
                panels["same_" + label].record(same)
                if seen == INSIDE.tight:
                    panels["four_" + label].record(same)
    if start != len(evidence):
        raise ValueError("Missing arrangement records")
    print("panel n orders actual_full alone other_full gains losses neutral", *NAMES)
    for label, results in sorted(panels.items()):
        results.output(label)


class Assignments:
    """Compare the two assignments of genuine continuations to their openings."""

    def __init__(self) -> None:
        """Count equal outcomes explicitly."""
        self.count = self.both = self.actual = self.other = 0
        self.wins = [0] * (len(NAMES) + len(FIRST))
        self.losses = [0] * len(self.wins)

    def record(self, values: tuple[int, ...], k: int) -> None:
        """Check invariances and record pooled scores across both cuts."""
        a = ACROSS.scores(values[:2])
        b = ACROSS.scores(values[2:])
        if k >= 2 and (a[0] != b[0] or a[6] != b[6]):
            raise ValueError("Contiguous triples changed")
        if k == 4 and a[4][0] - b[4][0] != a[7][0] - b[7][0]:
            raise ValueError("A later position affected a four-word exchange")
        self.count += 1
        self.both += a[4] == b[4] == (80, 0)
        self.actual += a[4] == (80, 0) and a[4] > b[4]
        self.other += b[4] == (80, 0) and a[4] < b[4]
        for i, (own, swap) in enumerate(zip(a, b, strict=True)):
            self.wins[i] += own > swap
            self.losses[i] += own < swap

    def output(self, label: str) -> None:
        """Report original-only, both and exchange-only full support."""
        print(
            label,
            self.count,
            self.actual,
            self.both,
            self.other,
            *(
                f"{w}/{self.count - w - loss}/{loss}"
                for w, loss in zip(self.wins, self.losses, strict=True)
            ),
        )


def assignments(work: Path) -> None:
    """Include lexical choices and complete local evidence as separate controls."""
    panels: dict[str, Assignments] = defaultdict(Assignments)
    data = read(CROSS_CELLS, work / "cross.cells")
    for (k, _, _, sparse, lexical, alpha), cells in zip(
        read(LINK, work / "links"), data, strict=True
    ):
        names = ["all"]
        tight = all(b & ACROSS.tight == ACROSS.tight for b in cells)
        if sparse:
            names.append("sparse")
        if alpha:
            names.append("alpha")
        if tight:
            names.append("tight")
        if lexical:
            names.append("lexical")
            if tight:
                names.append("lexical_tight")
        for name in names:
            panels[f"{k}_{name}"].record(cells, k)
    print("panel n original_only both other_only", *NAMES, *FIRST)
    for name, results in sorted(panels.items()):
        results.output(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    folder = root / "prose" / "overlap" / "collections" / str(args.split)
    orders(folder)
    assignments(folder)
