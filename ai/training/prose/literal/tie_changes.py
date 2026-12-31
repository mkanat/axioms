"""Locate the shorter alignment deciding each tie, then check the scored changes."""

from __future__ import annotations

import argparse
import csv
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.literal.confirm import tool

type Row = dict[str, str]
type Key = tuple[str, str, str]


def read(table: Path) -> list[Row]:
    """Load a small aggregate table."""
    with table.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def changes(table: Path) -> dict[Key, Row]:
    """Require every breakdown to be a partition of the same changed cuts."""
    totals = {}
    cells: dict[tuple[Key, str], Counter[str]] = defaultdict(Counter)
    fields = ("changed", "gains", "losses")
    for r in read(table):
        key = (r["scope"], r["base"], r["objective"])
        if r["group"] == "all":
            totals[key] = r
        else:
            for field in fields:
                cells[(key, r["group"])][field] += int(r[field])
    for (k, group), c in cells.items():
        if any(int(totals[k][v]) != c[v] for v in fields):
            raise ValueError(("Inconsistent tie breakdown", k, group))
    if len(totals) != 12 or any(
        int(r["changed"]) and sum(k == key for k, _ in cells) != 8
        for key, r in totals.items()
    ):
        raise ValueError("Missing contrast or category")
    return totals


def verify(out: Path, split: str, table: Path) -> None:
    """Recover net changes and original paired results on all and clear rows."""
    totals = {(r["scope"], r["rule"]): r for r in read(out / f"{split}.totals.tsv")}
    pairs = {
        (r["scope"], r["objective"], r["base"], r["trial"]): r
        for r in read(out / f"{split}.paired.tsv")
        if r["group"] == "all"
    }
    for (scope, base, objective), row in changes(table).items():
        original = base + ("_col" if objective == "next" else "")
        short = "short_" + original
        before = int(totals[(scope, original)][objective])
        after = int(totals[(scope, short)][objective])
        if after - before != int(row["gains"]) - int(row["losses"]):
            raise ValueError(("Inconsistent score change", row))
        if objective in {"next", "six"}:
            prior = pairs[(scope, objective, original, short)]
            # A page with no changed reply is absent here and cannot win or lose.
            keys = (
                "changed",
                "gains",
                "losses",
                "up",
                "down",
                "first_changed",
                "first_gains",
                "first_losses",
            )
            if any(row[k] != prior[k] for k in keys):
                raise ValueError(("Inconsistent pair", row, prior))


def run(base: Path, split: str) -> None:
    """Write a training-only evidence file before opening any outcomes."""
    out = base / "prose" / "literal"
    with tempfile.TemporaryDirectory(dir=out) as temporary:
        folder = Path(temporary)
        evidence = folder / "changes"
        scores = folder / "changes.tsv"
        subprocess.run([tool(folder, "tie_changes"), base, split, evidence], check=True)
        subprocess.run(
            [tool(folder, "tie_scores"), base, split, evidence, scores], check=True
        )
        verify(out, split, scores)
        for path in (evidence, scores):
            path.replace(out / f"{split}.{path.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
