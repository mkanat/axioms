"""Compare the fixed joint and initial-Collection decisions on the same book openings."""

from __future__ import annotations

import argparse
import csv
from bisect import bisect_right
from dataclasses import dataclass
from heapq import merge
from itertools import groupby
from operator import itemgetter
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.books.prepare import BASE
from ai.training.prose.joint.books.run import study
from ai.training.prose.joint.check.collect import words
from ai.training.prose.joint.run import WORK
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Reply = tuple[int, ...]
type Key = tuple[int, str, str, str]
type Decisions = dict[Key, Contrast]


def ledger(path: Path, name: str) -> Iterator[tuple[int, str, Reply]]:
    """Allow an empty file when no proposed change was available."""
    item = Struct("<7I")
    previous = -1
    with path.open("rb") as f:
        while chunk := f.read(item.size):
            i, *rest = item.unpack(chunk)
            if i <= previous:
                raise ValueError("Duplicated or unordered assignment")
            previous = i
            yield i, name, tuple(rest)


@dataclass
class Contrast:
    """Count exact choices and retain signs over the books where they arise."""

    n: int = 0
    books: int = 0
    changed: int = 0
    before: int = 0
    after: int = 0
    gain: int = 0
    loss: int = 0
    up: int = 0
    down: int = 0
    prior: int = -1
    delta: int = 0

    def close(self) -> None:
        """Close the previous book."""
        self.up += self.delta > 0
        self.down += self.delta < 0
        self.delta = 0

    def compare(self, page: int, old: Reply, new: Reply, actual: Reply) -> None:
        """Read one decision with neither side allowed to change."""
        if page != self.prior:
            self.close()
            self.prior = page
            self.books += 1
        self.n += 1
        self.changed += old != new
        self.before += old == actual
        self.after += new == actual
        self.gain += old != actual == new
        self.loss += old == actual != new
        self.delta += int(new == actual) - int(old == actual)

    def values(self) -> tuple[int, ...]:
        """Provide the fixed field order."""
        self.close()
        return (
            self.n,
            self.books,
            self.changed,
            self.before,
            self.after,
            self.gain,
            self.loss,
            self.up,
            self.down,
        )


def source(text: memoryview[int], p: int, h: int) -> Reply:
    """Decode One, including any boundary short of six."""
    if not p:
        return (2**32 - 1,) * h
    out = [0] * h
    for j in range(h):
        out[j] = text[p + j + 1]
        if not out[j]:
            break
    return tuple(out)


class Study:
    """Load only page and spelling tables from the specified corpus."""

    def __init__(self, split: str, *, pilot: bool) -> None:
        """Open the common books tables."""
        root = home(pilot=True) if pilot else BASE
        base = root / "prose"
        self.text = words(base / split / "text")
        self.starts = [x - r - 2 for r, x in enumerate(words(base / split / "starts"))]
        self.pages = words(base / split / "pages")
        self.truth = words(base / "overlap" / f"{split}.six")
        self.shared = words(base / "overlap" / f"{split}.rows")
        self.one = words(base / "literal" / f"{split}.one")
        self.train = words(root / "links" / "index" / "text")

    def record(
        self, rows: Decisions, h: int, i: int, choices: dict[str, Reply]
    ) -> None:
        """Categorize the intersection after both decisions."""
        row = bisect_right(self.starts, i) - 1
        at = i + row + 3
        correct = tuple(self.text[at : at + h])
        if h == 6 and (len(correct) < h or not all(correct)):
            return
        one = source(self.train, self.one[8 * i + (5 if h == 1 else 3)], h)
        page = self.pages[row]
        clear = not any(self.shared[2 * row : 2 * row + 2])
        unseen = self.truth[i] == 0
        a, b = (choices.get(k, one)[:h] for k in ("opening", "joint"))
        if len(choices) == 2:
            role = "agree" if a == b else "differ"
        else:
            role = next(iter(choices)) + "_only"
        for group, take in (("all", True), ("clear", clear), ("new_six", unseen)):
            if not take:
                continue
            for method, x, y in (
                ("joint_over_opening", a, b),
                ("opening_over_one", one, a),
                ("joint_over_one", one, b),
            ):
                rows.setdefault((h, group, role, method), Contrast()).compare(
                    page, x, y, correct
                )


def compare(split: str, *, pilot: bool) -> None:
    """Read the union of assigned openings, keeping all agreements."""
    entries = Study(split, pilot=pilot)
    out = study(pilot=pilot)
    other = WORK.parent / "opening" / ("pilot" if pilot else "books")
    panels: Decisions = {}
    for h, left, right in ((1, "column", "next"), (6, "primary", "six")):
        a = ledger(other / f"{split}.{left}", "opening")
        b = ledger(out / f"{split}.{right}", "joint")
        for i, group in groupby(merge(a, b), key=itemgetter(0)):
            choices = {name: reply for _, name, reply in group}
            entries.record(panels, h, i, choices)
    with (out / f"{split}.opening.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "horizon",
                "group",
                "availability",
                "method",
                "n",
                "books",
                "changed",
                "before",
                "after",
                "gain",
                "loss",
                "up",
                "down",
            ]
        )
        for key, panel in sorted(panels.items()):
            writer.writerow([*key, *panel.values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    compare(args.split, pilot=args.pilot)
