"""Summarize paired gains without assuming neighboring cuts are independent."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import astuple, dataclass, fields
from math import sqrt
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.novel import DRAFT, PROMPTS, draft_text
from ai.training.revisions.continuation.tables import MISSING, Written

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Words

WRITERS = (
    "current6",
    "base6",
    "bridge6",
    "marked6",
    "combined6",
    "base1",
    "marked1",
    "columns1",
    "base_col1",
    "marked_col1",
    "combined_col1",
    "copy",
    "wrong_old6",
    "once6",
    "origin6",
    "donor6",
)
DRAFT_PAIRS = (
    (3, 1),
    (3, 2),
    (3, 11),
    (3, 12),
    (3, 13),
    (3, 14),
    (3, 15),
    (3, 6),
    (3, 0),
    (4, 3),
    (6, 5),
    (9, 8),
    (10, 9),
)
KEYS = {
    ("marked", "base", 6),
    ("marked_col", "base_col", 1),
    ("combined", "base", 6),
    ("combined_col", "base_col", 1),
    ("marked", "rotated", 6),
    ("marked", "late", 6),
    ("marked", "raw", 6),
    ("marked", "donor", 6),
    ("marked", "bridge", 6),
}


def interval(
    n: int, pages: int, delta: int, sums: tuple[int, int, int]
) -> tuple[str, str, str]:
    """Use the page totals and sum of squared centered differences."""
    if not n:
        return ("", "", "")
    d = delta / n
    if pages < 2:
        return (f"{d:.10f}", "", "")
    nn, mm, mn = sums
    var = max(0.0, mm - 2 * d * mn + d * d * nn)
    margin = 1.96 * sqrt((pages / (pages - 1)) * var) / n
    return (f"{d:.10f}", f"{d - margin:.10f}", f"{d + margin:.10f}")


def rows(path: Path) -> Iterator[tuple[str, ...]]:
    """Check paired counts against the score table, then add selected intervals."""
    with (path / "scores.tsv").open(encoding="ascii") as stream:
        scores = {
            (r["group"], r["rule"]): r for r in csv.DictReader(stream, delimiter="\t")
        }
    with (path / "paired.tsv").open(encoding="ascii") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            g, method, control = row["group"], row["a"], row["b"]
            for k, field, opportunities in ((1, "first", "n"), (6, "six", "n6")):
                n = int(row[opportunities])
                pages = int(row[f"pages{k}"])
                hits = scores[(g, method)][field]
                other = scores[(g, control)][field]
                delta = int(row[f"wins{k}"]) - int(row[f"losses{k}"])
                if int(hits) - int(other) != delta:
                    raise ValueError("Paired and individual scores disagree")
                if not n or (method, control, k) not in KEYS:
                    continue
                totals = (int(row[f"nn{k}"]), int(row[f"mm{k}"]), int(row[f"mn{k}"]))
                yield (
                    g,
                    method,
                    control,
                    str(k),
                    str(n),
                    str(pages),
                    hits,
                    other,
                    *interval(n, pages, delta, totals),
                )


@dataclass
class Comparison:
    """An opportunity contributes once per page in each draft cohort."""

    n: int = 0
    changed: int = 0
    hit: int = 0
    other: int = 0
    win: int = 0
    loss: int = 0

    def add(self, truth: Words, a: Words, b: Words) -> None:
        """Score exact leading positions, counting stops before k as misses."""
        self.n += 1
        self.changed += a != b
        self.hit += a == truth
        self.other += b == truth
        self.win += a == truth != b
        self.loss += b == truth != a

    def limits(self) -> tuple[str, str, str]:
        """For one cut per page, use the paired difference on that cut."""
        d = self.win - self.loss
        return interval(self.n, self.n, d, (self.n, self.win + self.loss, d))


type Block = tuple[str, int, str, str]


def record(table: dict[Block, Comparison], packet: Words, words: Words) -> None:
    """Use a common prompt and stop each writer at the same horizon."""
    drafts = [draft_text(packet, i) for i in range(len(WRITERS))]
    for j, group in enumerate(PROMPTS):
        if not (packet[1] & (1 << j)):
            continue
        for k in (6, 12, 24, 36):
            if len(words) < k:
                continue
            actual = words[:k]
            written = [d[:k] for d in drafts]
            for x, y in DRAFT_PAIRS:
                if y == 12 and packet[2] == MISSING:
                    continue
                key = group, k, WRITERS[x], WRITERS[y]
                table[key].add(actual, written[x], written[y])


def paired(folder: Path) -> dict[Block, Comparison]:
    """Require unique prompts for each page and group."""
    ledger = Written(folder)
    data = mapped(folder / "written" / "drafts")
    table: dict[Block, Comparison] = defaultdict(Comparison)
    last = -1
    flags = 0
    for packet in DRAFT.iter_unpack(data):
        row, cut = ledger.locate(packet[0])
        if row != last:
            last = row
            flags = 0
        if flags & packet[1]:
            raise ValueError("Repeated prompt per page")
        flags |= packet[1]
        record(table, packet, ledger.current.row(row)[cut:])
    return table


def report(folder: Path) -> None:
    """Save the compact checks and interval estimates."""
    path = folder / "results"
    with (path / "intervals.tsv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "group",
                "method",
                "control",
                "k",
                "n",
                "pages",
                "hits",
                "other",
                "difference",
                "lower",
                "upper",
            ]
        )
        writer.writerows(rows(path))
    summaries = paired(folder)
    with (path / "draft_pairs.tsv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "group",
                "k",
                "method",
                "control",
                *(f.name for f in fields(Comparison)),
                "difference",
                "lower",
                "upper",
            ]
        )
        for key, item in sorted(summaries.items()):
            writer.writerow([*key, *astuple(item), *item.limits()])
