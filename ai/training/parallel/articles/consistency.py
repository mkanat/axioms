"""Check individual signed revisions and agreement among separately computed totals."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.parallel.articles.feedback.revisit import WORK as FEEDBACK
from ai.training.parallel.articles.forecast import folded, forecasts
from ai.training.parallel.articles.origins import SUFFIX, prompts
from ai.training.parallel.articles.reciprocal.check import WORK as RECIPROCAL
from ai.training.parallel.articles.reciprocal.check import claims
from ai.training.parallel.articles.tables import DEST, Results

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.adapt import Move


def placement(x: Move, old: Row, new: Row) -> None:
    """Check the exact origin, intervening symbols, displaced span and proposed occupant."""
    i = x.gap.position
    j = i + len(x.gap.previous)
    start = x.gap.after.fixed
    if old[i:j] != x.gap.previous or new[:i] != old[:i]:
        raise ValueError("Misplaced revision")
    visible = (
        old[i - len(start) : i]
        if x.gap.after.direction == 1
        else old[j : j + len(start)]
    )
    required = tuple(x.new.term.split())
    width = min(len(required), len(new) - i)
    if visible != start or width < 1 or folded(new[i : i + width]) != required[:width]:
        raise ValueError("Wrong origin or newly written spelling")


def cues(split: str) -> None:
    """Verify the exclusion and predicted interval on every recorded intervention."""
    total = 0
    for q, f, line in zip(prompts(split), forecasts(split), claims(split), strict=True):
        if (
            q.key() != (f.row, f.cut)
            or q.key() != line.key
            or len(line.choices) != f.changed
        ):
            raise ValueError("Incorrect forecast")
        for k, change in line.choices.items():
            if change.gap.before.omit != q.start[-SUFFIX:]:
                raise ValueError("Different omitted cue")
            placement(change, f.answers["agreement"], f.answers[k])
            total += 1
    print(split, total, "signed decisions checked against prompts and forecasts")


def rows(file: Path) -> Iterator[dict[str, str]]:
    """Read all rows of a published aggregate table with named columns."""
    with file.open(encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


def totals(split: str) -> None:
    """Require the same results and denominators wherever measurements overlap."""
    data = Results.read(split)
    original = data.groups["screened"]
    scores = original["hits"]
    events = {
        row["group"]: row
        for row in rows(RECIPROCAL / f"{split}.tsv")
        if row["target_pages"] == "0"
    }
    for label, method in (("majority", "majority"), ("actual_two", "two")):
        base = original["pairs"][f"exact {method} agreement"]
        for k in (
            "different",
            "wins",
            "losses",
            "net",
            "winning_pages",
            "losing_pages",
        ):
            if int(events[label][k]) != base[k]:
                raise ValueError(f"Different {label} {k}")
    if (
        int(events["actual_outside"]["cases"])
        != data.groups["outside"]["hits"]["exact"]["requests"]
    ):
        raise ValueError("Different count of new visible words")
    control = next(
        x
        for x in rows(FEEDBACK / f"{split}.counts.tsv")
        if x["group"] == "original" and x["method"] == "whole"
    )
    if (
        int(control["complete"]) != scores["complete"]["vote_both"]
        or int(control["requests"]) != scores["complete"]["requests"]
    ):
        raise ValueError("The complete-ending control differs")
    for row in rows(DEST / f"{split}.exposure.tsv"):
        if row["group"] not in {"all", "new_sequence"}:
            continue
        short = row["horizon"] == "six"
        kind = "exact" if short else "complete"
        novel = "novel" if short else "new_whole"
        name = "screened" if row["group"] == "all" else novel
        counts = data.groups[name]["hits"][kind]
        if counts[row["name"]] != int(row["hits"]) or counts["requests"] != int(
            row["requests"]
        ):
            raise ValueError(f"Different word-inventory totals for {name}")
    print(split, "common totals verified")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    cli.add_argument("--cues-only", action="store_true")
    args = cli.parse_args()
    cues(args.split)
    if not args.cues_only:
        totals(args.split)
