"""Separate the effects of requiring three sites on one, two or three pages."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.literal.audit import HORIZON
from ai.training.prose.literal.check_scores import Paired, reply

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

BASE = ROOT / "prose"
OUTPUT = BASE / "literal"
NAMES = (
    "n",
    "changed",
    "before",
    "after",
    "gains",
    "losses",
    "pages",
    "up",
    "down",
    "first_changed",
    "first_gains",
    "first_losses",
)


def view(path: Path) -> memoryview[int]:
    """Read an existing evidence file as fixed-width unsigned integers."""
    return memoryview(mapped(path)).cast("I")


@dataclass(frozen=True)
class Gap:
    """An ending with three sites but fewer than three different articles."""

    page: int
    clear: bool
    pos: int
    left: int
    pages: int
    both: bool
    before: tuple[int, int]
    after: tuple[int, int]


def changes(split: str, directory: Path) -> Iterator[Gap]:
    """All cases where allowing shared pages actually adds a position."""
    rows = view(directory / split / "starts")
    pages = view(directory / split / "pages")
    screen = view(directory / "overlap" / f"{split}.rows")
    three = view(directory / "literal" / f"{split}.three")
    extra = view(directory / "literal" / f"{split}.extra")
    if len(rows) != len(pages) + 1 or len(screen) != len(pages) * 2:
        raise ValueError("Inconsistent row or page tables")
    row = 0
    for i, (base, width) in enumerate(zip(three[::8], extra[7::10], strict=True)):
        if width == base:
            continue
        if width < base:
            raise ValueError("Three-site width cannot be shorter")
        while i >= rows[row + 1] - row - 3:
            row += 1
        p = i + row + 2
        clear = not (screen[row * 2] or screen[row * 2 + 1])
        # Two is at least this wide exactly when a second page supports Sites.
        articles = 2 if extra[i * 10 + 4] >= width else 1
        yield Gap(
            pages[row],
            clear,
            p,
            rows[row + 1] - p - 2,
            articles,
            bool(base),
            (three[i * 8 + 5], three[i * 8 + 3]),
            (extra[i * 10 + 9], extra[i * 10 + 8]),
        )


def verify(path: Path, table: dict[tuple[str, str, str], Paired]) -> None:
    """Recover the difference of the ordinary totals on every affected cut."""
    with path.open(encoding="utf-8") as source:
        results = {
            (r["scope"], r["rule"]): r for r in csv.DictReader(source, delimiter="\t")
        }
    for scope in ("all", "clear"):
        for name, suffix in (("next", "_col"), ("six", "")):
            points = table[(scope, name, "all")].totals()
            a = int(results[(scope, "three" + suffix)][name])
            b = int(results[(scope, "sites" + suffix)][name])
            if points["gains"] - points["losses"] != b - a:
                raise ValueError("Different aggregate change")


def run(split: str, root: Path) -> None:
    """Pair Sites with Three before and after removing paragraphs with long overlaps."""
    directory = root / "prose"
    output = directory / "literal"
    text = view(directory / split / "text")
    train = view(root / "links" / "index" / "text")
    table: dict[tuple[str, str, str], Paired] = {}
    for gap in changes(split, directory):
        want = reply(text, gap.pos)
        groups = ["all", str(gap.pages)]
        if gap.both:
            groups.append(f"{gap.pages}_both")
        for j, (name, depth) in enumerate((("next", 1), ("six", HORIZON))):
            a = reply(train, gap.before[j])
            b = reply(train, gap.after[j])
            for scope in ("all", "clear") if gap.clear else ("all",):
                for g in groups:
                    key = (scope, name, g)
                    if key not in table:
                        table[key] = Paired(depth)
                    table[key].take(gap.page, gap.left, want, a, b)
    verify(output / f"{split}.totals.tsv", table)
    with (output / f"{split}.repeated.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("scope", "objective", "pages_at_sites", *NAMES))
        for key, panel in sorted(table.items()):
            scores = panel.totals()
            writer.writerow((*key, *(scores[k] for k in NAMES)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(args.split, BASE / "pilot" if args.pilot else ROOT)
