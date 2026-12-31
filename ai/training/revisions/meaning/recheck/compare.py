"""Compare the saved independent reconstruction with the issued scores and tables."""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

DATA = Path("tmp/symbols/revisions/meaning")
# X, Y, spelling flags, first method, signed agreement in each forecast layout.
LAYOUTS = {"arcs": Struct("<4I56xI20x"), "pathways": Struct("<4I32xI20x")}
type Scores = tuple[int, ...]
type Cell = tuple[str, str]


def forecasts(name: str) -> Iterator[Scores]:
    """Read every proposed partner, including the unlabelled options."""
    record = LAYOUTS[name]
    with (DATA / "train" / f"{name}.scores").open("rb") as data:
        while block := data.read(record.size * 8192):
            yield from record.iter_unpack(block)


def check(file: Path, rows: Mapping[Cell, Sequence[int | str]]) -> None:
    """Check all published fields for each reconstructed row."""
    published = {}
    for line in file.read_text(encoding="ascii").splitlines()[1:]:
        scope, method, *values = line.split()
        published[(scope, method)] = values
    for key, counts in rows.items():
        if list(map(str, counts)) != published.get(key):
            raise ValueError(f"{file} {key}: {counts} vs {published.get(key)}")


def winner(rows: Sequence[Scores], column: int) -> int:
    """Find a unique positive leader by searching the entire list."""
    top = max(row[column] for row in rows)
    best = [row[1] for row in rows if row[column] == top]
    return best[0] if top and len(best) == 1 else 0


def compare_pairs(folder: Path, name: str, rule: str) -> None:
    """Check every known pair in both directions and rescore the open decisions."""
    labels: dict[tuple[int, int], bool] = {}
    remaining: dict[tuple[int, int], Scores] = {}
    with (folder / "pairs").open(encoding="ascii") as source:
        for line in source:
            a, b, kind, role, *counts = line.split()
            x, y = int(a), int(b)
            labels[(x, y)] = labels[(y, x)] = kind == "synonyms"
            if role == rule:
                remaining[(x, y)] = remaining[(y, x)] = tuple(map(int, counts))
    expected = len(remaining)
    tallies: dict[Cell, list[int]] = defaultdict(lambda: [0] * 7)
    for x, options in groupby(forecasts(name), key=itemgetter(0)):
        rows = list(options)
        for _, y, flags, score, signed in rows:
            if (x, y) in labels and remaining.pop((x, y), None) != (
                score,
                signed,
                int(bool(flags & 32)),
            ):
                raise ValueError(f"Unexpected {rule} proposal or support for {x}, {y}")
        for scope, pool in (
            ("broad", rows),
            ("strict", [r for r in rows if r[2] & 32]),
        ):
            if not pool:
                continue
            for method, column in ((rule, 3), ("signed", 4)):
                chosen = winner(pool, column)
                label = labels.get((x, chosen))
                for group in (
                    (scope, scope + "_multiple") if len(pool) > 1 else (scope,)
                ):
                    c = tallies[(group, method)]
                    c[0] += 1
                    c[1] += bool(chosen)
                    c[2] += label is not None
                    c[3] += label is True
                    c[4] += label is False
    if remaining:
        raise ValueError(f"{len(remaining)} missing {rule} proposals")
    if len(tallies) != 8:
        raise ValueError("Missing open rows")
    check(DATA / f"dictionary.{name}.open", tallies)
    print(rule, expected, "directed proposals and", len(tallies), "open rows matched")


def compare_choices(folder: Path, name: str, rule: str) -> None:
    """Calculate each published percentage and direction of change from individual X's."""
    groups: dict[str, list[Scores]] = defaultdict(list)
    with (folder / "origins").open(encoding="ascii") as details:
        next(details)
        for row in details:
            source, screen, panel, _, *counts = row.split()
            if source == rule and (screen == "all" or panel == "sense"):
                groups[screen if panel == "sense" else panel].append(
                    tuple(map(int, counts))
                )
    expected = {}
    for group, rows in groups.items():
        n = sum(r[0] for r in rows)
        for method, i in ((rule, 1), ("signed", 3)):
            wins, ties = sum(r[i] for r in rows), sum(r[i + 1] for r in rows)
            scores = [Fraction(2 * r[i] + r[i + 1], 2 * r[0]) for r in rows]
            percent = float(sum(scores, Fraction()) * 100 / len(rows))
            changes = [2 * r[i] + r[i + 1] - 2 * r[3] - r[4] for r in rows]
            expected[(group, method)] = [
                len(rows),
                n,
                wins,
                ties,
                n - wins - ties,
                f"{percent:.4f}",
                sum(c > 0 for c in changes),
                sum(c < 0 for c in changes),
            ]
    if len(expected) != 10:
        raise ValueError("Missing primary, strict or source checks")
    check(DATA / f"dictionary.{name}.choices", expected)
    print(rule, len(expected), "paired rows matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    for archive, method_name in (("arcs", "pages"), ("pathways", "third")):
        compare_choices(args.folder, archive, method_name)
        compare_pairs(args.folder, archive, method_name)
