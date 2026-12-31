"""Measure availability, copying and repetition without sending labels to writers."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import accumulate
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import DEST
from ai.training.corpus.descriptions.pieces import cover, ordered
from ai.training.corpus.encyclopedia import SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


class Pair(NamedTuple):
    """Case-folded complete token strings in the same article."""

    first: str
    short: str


def articles(source: Path, split: str) -> Iterator[Pair]:
    """Yield all rows, even where one or both fields are missing."""
    with (
        (source / f"{split}.first.txt").open(encoding="utf-8") as first,
        (source / f"{split}.clean.txt").open(encoding="utf-8") as short,
    ):
        for a, b in zip(first, short, strict=True):
            yield Pair(a.removesuffix("\n").casefold(), b.removesuffix("\n").casefold())


def relation(p: Pair) -> str:
    """Find the most restrictive literal placement of all description tokens."""
    if p.short == p.first:
        return "equal"
    if (" " + p.short + " ") in (" " + p.first + " "):
        return "run"
    words = p.first.split()
    target = p.short.split()
    remaining = iter(words)
    if all(x in remaining for x in target):
        return "ordered"
    if Counter(target) <= Counter(words):
        return "permuted"
    if set(target) <= set(words):
        return "reused"
    return "new"


def lengths(counts: Counter[int]) -> dict[str, int]:
    """Give nearest-rank lengths in tokens over positive lengths."""
    if not counts:
        return {}
    keys = sorted(counts)
    cumulative = list(accumulate(counts[k] for k in keys))

    def quantile(p: int) -> int:
        return next(
            k
            for k, n in zip(keys, cumulative, strict=True)
            if 100 * n >= p * cumulative[-1]
        )

    return {
        "p05": quantile(5),
        "p50": quantile(50),
        "p95": quantile(95),
        "p99": quantile(99),
        "max": keys[-1],
    }


class Counts:
    """Count distinct description strings and held-out matches exactly."""

    def __init__(self, source: Path, split: str) -> None:
        """Development never opens the test files."""
        self.source = source
        self.split = split
        self.earlier = SPLITS[: SPLITS.index(split)]
        self.members: Counter[Pair] = Counter()
        self.first: Counter[str] = Counter()
        self.short: Counter[str] = Counter()
        self.first_length: Counter[int] = Counter()
        self.short_length: Counter[int] = Counter()
        self.stats: Counter[str] = Counter()
        self.parts: Counter[str] = Counter()
        self.monotone: Counter[str] = Counter()

    def placement(self, p: Pair, kind: str) -> None:
        """Count freely repositioned spans and spans preserving physical order."""
        if kind in {"run", "equal"}:
            self.parts["1"] += 1
            self.monotone["1"] += 1
            return
        if kind == "new":
            return
        source = p.first.split()
        target = p.short.split()
        spans = cover(source, target)
        n = ordered(source, target)
        if (
            not spans
            or ((n is not None) != (kind == "ordered"))
            or (n and n < len(spans))
        ):
            raise ValueError("Inconsistent position tests")
        self.parts[str(len(spans))] += 1
        if n:
            self.monotone[str(n)] += 1
            self.stats["ordered_more_spans"] += n > len(spans)

    def measure(self) -> None:
        """For the training split, keep only frequencies of descriptions."""
        for p in articles(self.source, self.split):
            self.stats["pages"] += 1
            if not p.first or not p.short:
                self.stats[
                    "short_only" if p.short else "first_only" if p.first else "neither"
                ] += 1
                continue
            self.stats["pairs"] += 1
            kind = relation(p)
            self.stats[kind] += 1
            self.placement(p, kind)
            if kind == "new":
                absent = set(p.short.split()).difference(p.first.split())
                self.stats["new_alpha"] += any(w.isalpha() for w in absent)
                self.stats["new_no_letters"] += not any(
                    ch.isalpha() for w in absent for ch in w
                )
            self.stats["new_initial"] += (
                " " + p.short.partition(" ")[0] + " "
            ) not in (" " + p.first + " ")
            self.stats["paragraph_style_marker"] += "mw-parser-output" in p.first
            self.stats["paragraph_latex_marker"] += "displaystyle" in p.first
            self.stats["description_latex_marker"] += "displaystyle" in p.short
            self.stats["description_long"] += p.short.count(" ") >= 32
            self.short_length[p.short.count(" ") + 1] += 1
            self.first_length[p.first.count(" ") + 1] += 1
            self.short[p.short] += 1
            if self.earlier:
                self.members[p] += 1
                self.first[p.first] += 1
        self.stats["short_distinct"] = len(self.short)
        self.stats["short_singletons"] = sum(v == 1 for v in self.short.values())
        self.stats["short_most_frequent"] = max(self.short.values(), default=0)
        self.stats["short_top_ten"] = sum(v for _, v in self.short.most_common(10))
        if self.earlier:
            self.stats["first_distinct"] = len(self.first)
            self.stats["pair_distinct"] = len(self.members)

    def compare(self, other: str) -> dict[str, int]:
        """Count a match at most once per held-out occurrence, regardless of copies."""
        if other not in self.earlier:
            raise ValueError(f"Cannot compare {self.split} against {other}")
        exact, first, short = self.members.copy(), self.first.copy(), self.short.copy()
        counts: Counter[str] = Counter()
        for p in articles(self.source, other):
            if not p.short or not p.first:
                continue
            counts["pair"] += exact.pop(p, 0)
            counts["first"] += first.pop(p.first, 0)
            counts["short"] += short.pop(p.short, 0)
        counts["both_separately"] = sum(
            n for p, n in exact.items() if p.first not in first and p.short not in short
        )
        counts["neither"] = sum(
            n for p, n in exact.items() if p.first in first and p.short in short
        )
        counts["new_distinct_short"] = len(short)
        return dict(counts)

    def report(self) -> dict[str, dict[str, int]]:
        """Keep counts on all ordinals separate from measures on complete pairs."""
        return {
            "counts": dict(self.stats),
            "spans": dict(self.parts),
            "ordered": dict(self.monotone),
            "first_length": lengths(self.first_length),
            "short_length": lengths(self.short_length),
            **{key: self.compare(key) for key in self.earlier},
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    selected = parser.parse_args().split
    corpus = Counts(DEST, selected)
    corpus.measure()
    results = corpus.report()
    content = json.dumps(results, indent=2, sort_keys=True)
    (DEST / f"{selected}.quality.json").write_text(content + "\n", encoding="utf-8")
    print(content)
