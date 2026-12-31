"""Reconcile the seven compact tables without opening any underlying prose."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.natural.cases import LAST

if TYPE_CHECKING:
    from ai.training.prose.free.score import Panels


def table(path: Path, keys: int) -> Panels:
    """Read exact integer counts, rejecting duplicate cells and partial rows."""
    rows: Panels = {}
    with path.open(encoding="ascii") as stream:
        names = next(stream).split()[keys:]
        for line in stream:
            fields = line.split()
            key = tuple(fields[:keys])
            if key in rows:
                raise ValueError(("Duplicate cell", path, key))
            values = dict(zip(names, map(int, fields[keys:]), strict=True))
            if min(values.values()) < 0:
                raise ValueError(("Negative count", path, key))
            rows[key] = Counter(values)
    return rows


def same(a: int, b: int) -> None:
    """Require agreement, including on all zero totals."""
    if a != b:
        raise ValueError(("Different totals", a, b))


def authors(folder: Path) -> None:
    """Check forecast counts against all author pairs and distance denominators."""
    base = table(folder / "base.tsv", 1)
    distances = table(folder / "distances.tsv", 2)
    repeated = table(folder / "repeated.tsv", 1)
    forecasts = table(folder / "forecasts.tsv", 4)
    for (scope,), total in base.items():
        rows = [distances[(scope, str(d))] for d in range(1, LAST + 1)]
        out = repeated.get((scope,), Counter())
        same(total["possible"], sum(c["possible"] for c in rows))
        same(out["pairs"], sum(c["repeats"] for c in rows))
        for column in ("seen", "exact", "near", "halves", "literal"):
            same(out[column], sum(c[column] for c in rows))
        for select, eligible in (("overlap", rows[:5]), ("apart", rows[5:])):
            for k, name in (("3", "three"), ("5", "five")):
                yes = forecasts.get((scope, k, select, "repeat"), Counter())
                no = forecasts.get((scope, k, select, "other"), Counter())
                same(yes["pairs"] + no["pairs"], sum(r[name] for r in eligible))
                if k == "5" or select == "apart":
                    same(yes["pairs"], sum(r["repeats"] for r in eligible))
    for c in forecasts.values():
        same(c["exact"] - c["exact_only"], c["near"] - c["near_only"])
        if not (
            c["literal"] <= c["exact"] <= c["asked"] <= c["seen"] <= c["pairs"]
            and c["exact"] <= c["halves"] <= min(c["left"], c["right"])
            and c["varied_literal"] <= c["varied"] <= c["exact"]
            and c["near_only_asked"] <= c["near_only"]
        ):
            raise ValueError(("Contradictory supports", c))
    for c in table(folder / "matched.tsv", 2).values():
        same(c["sixes"], c["exact_higher"] + c["near_higher"] + c["ties"])


def panels(folder: Path) -> None:
    """Compare whole-draft and first-event counts on the same openings."""
    counts = table(folder / "panels.tsv", 2)
    support = table(folder / "support.tsv", 4)
    for (sample, name), c in counts.items():
        same(c["drafts"], counts[(sample, "author")]["drafts"])
        for source in ("T", "H", "either"):
            every = support.get((sample, name, "all", source), Counter())
            first = support.get((sample, name, "first", source), Counter())
            same(c["pairs"], every["pairs"])
            same(c["repeated"], first["pairs"])
            if name == "author":
                same(c["repeated"], c["both"])
                same(c["pairs"], every["on_path"])
        if not (
            c["common_pairs"] <= c["pairs"] <= c["possible"]
            and c["both"] + c["writer_only"] <= c["repeated"]
            and c["disjoint_six"] <= c["disjoint_five"] <= c["disjoint_three"]
        ):
            raise ValueError(("Contradictory panel counts", sample, name))


def check(folder: Path) -> None:
    """Check counts for one explicitly selected partition."""
    authors(folder)
    panels(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    check(parser.parse_args().folder)
