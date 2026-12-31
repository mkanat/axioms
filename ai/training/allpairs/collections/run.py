"""Close contiguous Collections, then compare variable-width assignments."""

from __future__ import annotations

import argparse
import json
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import combinations, groupby
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

type Span = tuple[str, ...]
type Mark = tuple[int, int]
type Scores = dict[str, list[Mark]]
WIDTHS = range(1, 6)
RULES = ("reverse", "words", "flat", "repeat", "root", "tree", "sample")


class Node(NamedTuple):
    """All positions in a suffix interval, with successful diverse cuts."""

    start: int
    stop: int
    diverse: bool
    cuts: tuple[int, ...]

    @property
    def passes(self) -> bool:
        """Leaves always pass. Compound nodes need a successful cut."""
        return bool(self.cuts)


class Index:
    """Index even single occurrences for the exhaustive comparison."""

    def __init__(self, rows: list[Span]) -> None:
        """Store row coordinates beside sorted suffixes."""
        self.rows = rows
        self.positions = sorted(
            ((r, i) for r, row in enumerate(rows) for i in range(len(row))),
            key=lambda p: rows[p[0]][p[1] :],
        )
        self.suffixes = [rows[r][i:] for r, i in self.positions]
        self.upper = max((row[0] for row in self.suffixes), default="") + "\0"
        self.nodes: dict[Span, Node] = {}
        self.levels: list[list[int]] = []
        self.close()

    def count(self, span: Span) -> int:
        """Count all occurrences including overlapping ones."""
        return bisect_left(self.suffixes, (*span, self.upper)) - bisect_left(
            self.suffixes, span
        )

    def occurrences(self, span: Span) -> Iterator[tuple[int, int, int]]:
        """Yield row, start and exclusive end for a discovered origin."""
        node = self.nodes[span]
        for r, i in self.positions[node.start : node.stop]:
            yield r, i, i + len(span)

    def branches(self, start: int, stop: int, width: int) -> bool:
        """Test left and right diversity separately."""
        left: set[str | None] = set()
        right: set[str | None] = set()
        for j in range(start, stop):
            r, i = self.positions[j]
            row = self.rows[r]
            left.add(row[i - 1] if i else None)
            right.add(row[i + width] if i + width < len(row) else None)
            if len(left) > 1 and len(right) > 1:
                return True
        return False

    def close(self) -> None:
        """Extend each live prefix. All shorter recurrent children already exist."""
        current = [(0, len(self.positions))]
        width = 0
        while current:
            width += 1
            following: list[tuple[int, int]] = []
            counts = [0, 0, 0, 0]
            for lo, hi in current:
                i = lo
                while i < hi and len(self.suffixes[i]) < width:
                    i += 1
                for _, group in groupby(
                    range(i, hi), key=lambda j, w=width: self.suffixes[j][w - 1]
                ):
                    start = i
                    for j in group:
                        i = j + 1
                    if width > 1 and i - start < 2:
                        continue
                    span = self.suffixes[start][:width]
                    diverse = width == 1 or self.branches(start, i, width)
                    cuts = (
                        (0,)
                        if width == 1
                        else tuple(
                            k
                            for k in range(1, width)
                            if diverse
                            and self.nodes[span[:k]].passes
                            and self.nodes[span[k:]].passes
                        )
                    )
                    self.nodes[span] = Node(start, i, diverse, cuts)
                    counts[0] += 1
                    counts[1] += i - start
                    counts[2] += diverse
                    counts[3] += bool(cuts)
                    if i - start >= 2:
                        following.append((start, i))
            self.levels.append(counts)
            current = following


class Slot(NamedTuple):
    """Slot identified by row and start, with original tokens for evaluation."""

    row: int
    start: int
    fill: Span


def questions(rows: list[Span], *, hard: bool) -> Iterator[tuple[Slot, Slot]]:
    """Use every eligible start for the endpoint-matched control."""
    rng = Random(31)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    slots: dict[int, list[Slot]] = defaultdict(list)
    for r, row in enumerate(rows):
        for w in WIDTHS:
            candidates = [
                Slot(r, i, row[i : i + w])
                for i in range(1, len(row) - w)
                if all(t.isalpha() for t in row[i - 1 : i + w + 1])
            ]
            if candidates:
                slots[w].extend(candidates if hard else [rng.choice(candidates)])

    def key(slot: Slot) -> Span:
        return (slot.fill[0], slot.fill[-1]) if hard else ()

    for a, b in combinations(WIDTHS, 2):
        left = slots[a].copy()
        right = slots[b].copy()
        rng.shuffle(left)
        rng.shuffle(right)
        buckets: dict[Span, list[Slot]] = defaultdict(list)
        for item in right:
            buckets[key(item)].append(item)
        for x in left:
            bucket = buckets[key(x)]
            for j in range(len(bucket) - 1, -1, -1):
                if bucket[j].row != x.row:
                    yield x, bucket.pop(j)
                    break


def join(
    index: Index, scores: Scores, outer: Span, fill: Span, *, before: bool
) -> bool:
    """Extend in both directions while the whole span has a witness."""
    full = False
    for i in range(1, len(fill) + 1):
        inside = fill[:i] if before else fill[-i:]
        for j in range(1, len(outer) + 1):
            outside = outer[-j:] if before else outer[:j]
            span = outside + inside if before else inside + outside
            if i == j == 1:
                rev = index.count(span[::-1])
                if rev:
                    scores["reverse"].append((2, rev))
            count = index.count(span)
            if not count:
                if j == 1:
                    return full
                break
            full |= i == len(fill)
            mark = (i + j, count)
            scores["flat"].append(mark)
            if i == j == 1:
                scores["words"].append(mark)
            x = index.nodes.get(inside)
            y = index.nodes.get(outside)
            if x and y:
                scores["repeat"].append(mark)
                if x.diverse and y.diverse:
                    scores["root"].append(mark)
                if x.passes and y.passes:
                    scores["tree"].append(mark)
                    if i > 1 and j > 1:
                        scores["both"].append(mark)
    return full


def assignment(
    index: Index, rows: list[Span], slots: tuple[Slot, Slot], *, swap: bool
) -> tuple[Scores, bool]:
    """Keep the original slot sides fixed when the other fill moves in."""
    scores: Scores = {rule: [] for rule in (*RULES, "both")}
    full = False
    for slot, source in zip(slots, slots[::-1] if swap else slots, strict=True):
        row = rows[slot.row]
        full |= join(index, scores, row[: slot.start], source.fill, before=True)
        full |= join(
            index, scores, row[slot.start + len(slot.fill) :], source.fill, before=False
        )
    return scores, full


def evaluate(
    index: Index, rows: list[Span], slots: tuple[Slot, Slot], rng: Random
) -> tuple[list[str], dict[str, int]]:
    """Compare original and exchanged placements, keeping both opportunities."""
    a, full = assignment(index, rows, slots, swap=False)
    b, _ = assignment(index, rows, slots, swap=True)
    pool = [(side, mark) for side in (a, b) for mark in side["repeat"]]
    for side, mark in rng.sample(pool, len(a["tree"]) + len(b["tree"])):
        side["sample"].append(mark)
    credit: dict[str, int] = {}
    for rule in RULES:
        x, y = sorted(a[rule], reverse=True), sorted(b[rule], reverse=True)
        credit[rule] = 1 + (x > y) - (x < y)
    groups = ["all"]
    if not full:
        groups.append("unseen")
    if any(side["tree"] != side["root"] for side in (a, b)):
        groups.append("filtered")
    if any(w > 2 for side in (a, b) for w, _ in side["tree"]):
        groups.append("compound")
    if a["both"] or b["both"]:
        groups.append("both")
    return groups, credit


def summarize(index: Index, rows: list[Span], *, hard: bool) -> dict[str, Counter[str]]:
    """Count wins, ties, losses, changes against each reference."""
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    rng = Random(47)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    for slots in questions(rows, hard=hard):
        groups, credit = evaluate(index, rows, slots, rng)
        for name in groups:
            counts = totals[name]
            counts["n"] += 1
            for rule, score in credit.items():
                counts[rule + ("-", "=", "+")[score]] += 1
                difference = credit["tree"] - score
                if difference:
                    counts[rule + "->tree" + str(difference)] += 1
    return totals


def read(split: str) -> list[Span]:
    """Read prepared Brown rows."""
    with Path(f"tmp/symbols/brown/{split}.txt").open(encoding="utf8") as source:
        return [tuple(line.casefold().split()) for line in source]


def main() -> None:
    """Print compact training and evaluation counts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    index = Index(read("train"))
    rows = read(args.split)
    results = {
        "levels": index.levels,
        "random": summarize(index, rows, hard=False),
        "matched": summarize(index, rows, hard=True),
    }
    print(json.dumps(results, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
