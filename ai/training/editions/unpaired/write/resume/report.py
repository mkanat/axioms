"""Pool the resumption comparisons and retain directional and book checks."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import fields
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.write.resume.read import conditions
from ai.training.editions.unpaired.write.resume.run import CONDITIONS
from ai.training.editions.unpaired.write.resume.score import Counts
from ai.training.editions.unpaired.write.run import COHORT, OUT, Job, safe

if TYPE_CHECKING:
    from collections.abc import Iterator

METRICS = tuple(f.name for f in fields(Counts))
HEADER = ("direction", "book", "condition", "panel", "method", *METRICS)
MAIN = ("eligible", "written", "matched", "missed", "boundary", "inside", "far")
BOOKS = ("written", "matched", "far")
FAR = (
    "n",
    "ordinary",
    "hide",
    "neighbor",
    "hide_only",
    "neighbor_only",
    "both",
    "neither",
)


class Cell(NamedTuple):
    """An explicit cross-tab including the direction and book axes."""

    direction: str
    book: str
    condition: str
    panel: str
    method: str

    def groups(self) -> Iterator[Cell]:
        """Retain totals, key diagnostics by direction and primary outcomes by book."""
        yield self._replace(direction="all", book="all")
        if self.panel in MAIN:
            yield self._replace(book="all")
        if (
            self.condition == "second"
            and self.panel in BOOKS
            and self.method in {"kept", "reset", "pinned", "hide", "neighbor"}
        ):
            yield self._replace(direction="all")


def pooled(job: Job) -> Iterator[tuple[Cell, Counter[str]]]:
    """Read all nonempty cells and check the paired arithmetic."""
    table = {}
    with (job.out / "by_book.tsv").open(encoding="utf-8") as source:
        if tuple(source.readline().split()) != HEADER:
            raise ValueError("Invalid resumption header")
        for line in source:
            data = line.split()
            cell = Cell(*data[:5])
            if cell.direction != job.direction or cell in table:
                raise ValueError("Unexpected or duplicate result cell")
            counts = Counter(dict(zip(METRICS, map(int, data[5:]), strict=True)))
            if min(counts.values()) < 0 or max(counts.values()) > counts["n"]:
                raise ValueError("Invalid resumption counts")
            table[cell] = counts
    for cell, counts in table.items():
        kept = table[cell._replace(method="kept")]
        reset = table[cell._replace(method="reset")]
        if counts["n"] != kept["n"] or counts["ready"] != kept["ready"]:
            raise ValueError("Mismatched resumption denominators")
        if counts["same"] - reset["same"] != counts["restored"] - counts["disrupted"]:
            raise ValueError("Unbalanced reset comparison")
        for metric in ("six", "end", "whole"):
            if (
                counts[metric] - kept[metric]
                != counts[metric + "_gain"] - counts[metric + "_loss"]
            ):
                raise ValueError("Unbalanced uninterrupted comparison")
        for group in cell.groups():
            yield group, counts


def paired(job: Job) -> Iterator[tuple[tuple[str, str, str], Counter[str]]]:
    """Pair restoration under the chosen distant occurrence and its next neighbor."""
    for condition, rows in conditions(job).items():
        for example in rows.values():
            own = example.own
            if not own.hide:
                continue
            changed = own.kept != own.reset
            hide = own.kept == own.hide
            neighbor = own.kept == own.neighbor
            values = (
                True,
                not changed,
                hide,
                neighbor,
                hide and not neighbor,
                neighbor and not hide,
                hide and neighbor,
                not hide and not neighbor,
            )
            c = Counter(dict(zip(FAR, map(int, values), strict=True)))
            for panel in ("far", "far_changed") if changed else ("far",):
                yield (job.direction, condition, panel), c
                yield ("all", condition, panel), c


def report(directions: list[str], folder: Path) -> None:
    """Keep the two pilot directions separate from any later test directions."""
    if (
        not directions
        or len(set(directions)) != len(directions)
        or any(not safe(d) or d == "all" for d in directions)
    ):
        raise ValueError("Supply distinct directions")
    old = {"bbe-ylt", "ylt-bbe"}
    if old.intersection(directions) and set(directions) - old:
        raise ValueError("Mixed development and test directions")
    total: dict[Cell, Counter[str]] = defaultdict(Counter)
    contrast: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    for direction in sorted(directions):
        job = Job(direction, COHORT / direction, OUT / direction / "resume", CONDITIONS)
        for cell, counts in pooled(job):
            total[cell].update(counts)
        for label, counts in paired(job):
            contrast[label].update(counts)
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "replay.tsv").open("w", encoding="utf-8") as out:
        print(*HEADER, sep="\t", file=out)
        for cell, counts in sorted(total.items()):
            print(*cell, *(counts[f] for f in METRICS), sep="\t", file=out)
    with (folder / "distant.tsv").open("w", encoding="utf-8") as out:
        print("direction", "condition", "panel", *FAR, sep="\t", file=out)
        for label, counts in sorted(contrast.items()):
            where, name, panel = label
            for method, key in (
                ("reset", "ordinary"),
                ("hide", "hide"),
                ("neighbor", "neighbor"),
            ):
                if panel == "far" or where == "all":
                    values = total[Cell(where, "all", name, panel, method)]
                    if values["n"] != counts["n"] or values["same"] != counts[key]:
                        raise ValueError("Inconsistent distant intervention")
            print(*label, *(counts[f] for f in FAR), sep="\t", file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directions", nargs="+")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    report(args.directions, args.out)
