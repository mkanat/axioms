"""Exact ranks among all permutations, with the observed words supplied."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import cache
from math import factorial, prod
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from .columns import Roles
from .data import END, PANELS, SOURCE, START, WORK, Text, divide, lines
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line
    from .score import Values

type Square = list[list[int]]
METHODS = ("word", "two", "sign1", "sign2", "role", "role-word", "slot", "combined")


@cache
def subsets(n: int) -> list[list[int]]:
    """List the supplied word indices belonging to each subset."""
    return [[i for i in range(n) if mask >> i & 1] for mask in range(1 << n)]


@dataclass(frozen=True)
class Rank:
    """Count distinct worse, tied and better orders, including the original."""

    below: int
    equal: int
    above: int

    def metrics(self) -> tuple[float, ...]:
        """Return strict and tie-adjusted recovery, chance and rank."""
        total = self.below + self.equal + self.above
        return (
            float(self.above == 0 and self.equal == 1),
            float(self.above == 0),
            0.0 if self.above else 1 / self.equal,
            1 / total,
            (self.below + 0.5 * self.equal) / total,
            self.equal / total,
        )


def histogram(edges: Square, slots: Square) -> Counter[int]:
    """Accumulate an exact score distribution over labelled permutations.

    Encode each coefficient in its own block of bits. A score increase
    shifts a polynomial. At most n! paths can reach any coefficient, so
    there is no carry between blocks. Boundary arcs use index n.
    """
    n = len(slots)
    width = factorial(n).bit_length()
    offset = min(min(r) for r in edges)
    gap = min(min(r) for r in slots)
    arcs = [[(v - offset) * width for v in line] for line in edges]
    place = [[(v - gap) * width for v in line] for line in slots]
    packed = _accumulate(arcs, place)
    dist: Counter[int] = Counter()
    score = (n + 1) * offset + n * gap
    while packed:
        value = packed & ((1 << width) - 1)
        if value:
            dist[score] = value
        packed >>= width
        score += 1
    if dist.total() != factorial(n):
        raise ValueError("Missing permutation")
    return dist


def _accumulate(arcs: Square, place: Square) -> int:
    """Extend each subset by each possible choice of its last token."""
    n = len(place)
    members = subsets(n)
    paths = [[0] * n for _ in members]
    for mask in range(1, len(members)):
        active = members[mask]
        index = len(active) - 1
        for y in active:
            prev = mask ^ (1 << y)
            if not prev:
                paths[mask][y] = 1 << (arcs[n][y] + place[0][y])
                continue
            old = paths[prev]
            total = 0
            for x in members[prev]:
                total += old[x] << arcs[x][y]
            paths[mask][y] = total << place[index][y]
    return sum(paths[-1][x] << arcs[x][n] for x in range(n))


def rank(row: Line, edges: Square, slots: Square) -> Rank:
    """Use the recorded order only to locate its score in the distribution."""
    n = len(row)
    copies = prod(factorial(m) for m in Counter(row).values())
    scores = histogram(edges, slots)
    observed = (
        edges[n][0]
        + edges[n - 1][n]
        + sum(edges[i][i + 1] for i in range(n - 1))
        + sum(slots[i][i] for i in range(n))
    )
    low = sum(v for k, v in scores.items() if k < observed)
    same = scores[observed]
    if not same or low % copies or same % copies:
        raise ValueError("Inconsistent multiplicities")
    return Rank(low // copies, same // copies, (scores.total() - low - same) // copies)


def questions(
    text: Text, roles: Roles, row: Line, cut: int
) -> Iterator[tuple[str, Square, Square]]:
    """Every method gets exactly the same multiset and visible endpoints."""
    given = row[cut : len(row) - cut]
    n = len(given)
    left = row[0] if cut else START
    right = row[-1] if cut else END
    votes = [
        [roles.contributions(x, y) for y in (*given, right)] for x in (*given, left)
    ]
    absolute = [
        [
            int((i + cut, w) in text.before)
            + int((len(row) - 1 - i - cut, w) in text.after)
            for w in given
        ]
        for i in range(n)
    ]
    no_slot = [[0] * n for _ in range(n)]
    for method, parts in zip(
        METHODS, ((0,), (1,), (2,), (3,), (2, 3), (0, 2, 3), (), (0, 2, 3)), strict=True
    ):
        edges = [[sum(v[k] for k in parts) for v in line] for line in votes]
        yield method, edges, absolute if method in {"slot", "combined"} else no_slot


def evaluate(job: tuple[Path, str]) -> list[Values]:
    """Predict order on every eligible line of one panel."""
    source, panel = job
    train, test = divide(source, panel)
    text = Text(lines(train))
    roles = Roles(text.rows)
    result: list[Values] = []
    for record in test:
        row = record.line
        for cut in (0, 1):
            given = row[cut : len(row) - cut]
            if not 3 <= len(given) <= 10:
                continue
            for method, edges, slots in questions(text, roles, row, cut):
                r = rank(given, edges, slots)
                result.append(
                    (
                        panel,
                        record.folio,
                        record.name,
                        "fixed" if cut else "free",
                        len(given),
                        method,
                        int(record.clear),
                        int(any(w not in text.words for w in given)),
                        r.below,
                        r.equal,
                        r.above,
                    )
                )
    return result


def summary(records: list[Values]) -> Iterator[Values]:
    """Stratify, then give lines or folios equal weight."""
    cells: dict[tuple[str, str, str, str], dict[str, list[tuple[float, ...]]]] = (
        defaultdict(lambda: defaultdict[(str, list[tuple[float, ...]])](list))
    )
    for panel, folio, _, mode, n, rule, clear, novel, low, same, high in records:
        metrics = Rank(int(low), int(same), int(high)).metrics()
        labels = [str(n), "all"]
        if clear:
            labels.append("clear")
        if novel:
            labels.append("unknown")
        for label in labels:
            cells[(str(panel), str(mode), label, str(rule))][str(folio)].append(metrics)
    for k, groups in sorted(cells.items()):
        rows = [r for g in groups.values() for r in g]
        means = [sum(r[4] for r in g) / len(g) for g in groups.values()]
        yield (
            *k,
            len(rows),
            len(groups),
            *(f"{sum(col):.9f}" for col in zip(*rows, strict=True)),
            f"{sum(means):.9f}",
            sum(m > 0.5 for m in means),
        )


def main() -> None:
    """Enumerate all orders up to ten movable words with repeated labels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        parts = pool.map(evaluate, [(args.source, panel) for panel in PANELS])
        detail = [r for group in parts for r in group]
    save(
        args.work / "order-rows.tsv",
        "panel folio locus hint movable method clear unknown below equal above",
        detail,
    )
    save(
        args.out / "order.tsv",
        "panel hint group method rows folios unique best credit chance rank tie folio_rank better_folios",
        summary(detail),
    )


if __name__ == "__main__":
    main()
