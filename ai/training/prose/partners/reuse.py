"""Separate distinct new placements from repeated recoveries and article effects."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.outcomes import References
from ai.training.prose.partners.records import MISSING, panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.partners.outcomes import Case
    from ai.training.prose.partners.records import Panel

COMPARISONS = (
    ("repeated", "pool"),
    ("product", "one"),
    ("product_repeated", "product"),
    ("product_repeated", "one"),
    ("reciprocal", "admitted_twice"),
    ("reciprocal", "pair_common"),
)
NOVEL = ("new", "admitted", "follow", "admitted_twice", "pair_common", "reciprocal")


@dataclass
class Placements:
    """Count exact x f pairs once even if they recur many times in evaluation."""

    offers: Counter[int] = field(default_factory=Counter)
    correct: Counter[int] = field(default_factory=Counter)
    pages: set[int] = field(default_factory=set)
    answers: set[int] = field(default_factory=set)
    clear: set[int] = field(default_factory=set)

    def add(self, t: Case, x: int, f: int) -> None:
        """Count a distinct recovery only at a cut where the proposal is correct."""
        pair = (x << 32) | f
        self.offers[pair] += 1
        if t.new:
            self.answers.add((x << 32) | t.words[0])
        if f == t.words[0]:
            if not t.new:
                raise ValueError("Unexpected previous placement")
            self.pages.add(t.page)
            self.correct[pair] += 1
            if t.clear:
                self.clear.add(pair)

    def columns(self) -> dict[str, int]:
        """Report occurrence counts, distinct pairs and concentration of hits."""
        return {
            "offers": self.offers.total(),
            "distinct_offers": len(self.offers),
            "distinct_new_targets": len(self.answers),
            "hits": self.correct.total(),
            "distinct_hits": len(self.correct),
            "distinct_clear_hits": len(self.clear),
            "distinct_x": len({k >> 32 for k in self.correct}),
            "distinct_f": len({k & (2**32 - 1) for k in self.correct}),
            "hit_pages": len(self.pages),
            "max_hits_same_pair": max(self.correct.values(), default=0),
        }


@dataclass
class Reuse:
    """Count sensitivity to repetition of the opening, x and article."""

    n: int = 0
    first_word: int = 0
    first_pair: int = 0
    by_page: Counter[int] = field(default_factory=Counter)
    by_word: Counter[int] = field(default_factory=Counter)
    pairs: set[int] = field(default_factory=set)

    def add(self, t: Case, p: Panel, trial: str, control: str) -> None:
        """Retain matched requests and process them in article order."""
        a, b = p.choice(trial), p.choice(control)
        if MISSING in {a, b}:
            return
        self.n += 1
        net = int(a[0] == t.words[0]) - int(b[0] == t.words[0])
        pair = (p.left << 32) | p.x
        if p.x not in self.by_word:
            self.first_word += net
        if pair not in self.pairs:
            self.first_pair += net
            self.pairs.add(pair)
        self.by_page[t.page] += net
        self.by_word[p.x] += net

    def columns(self) -> dict[str, int]:
        """Give the smallest and largest net change after dropping one group."""
        net = self.by_page.total()
        return {
            "n": self.n,
            "net": net,
            "pages": len(self.by_page),
            "drop_page_min": net - max(self.by_page.values(), default=0),
            "drop_page_max": net - min(self.by_page.values(), default=0),
            "distinct_x": len(self.by_word),
            "first_x_net": self.first_word,
            "drop_x_min": net - max(self.by_word.values(), default=0),
            "drop_x_max": net - min(self.by_word.values(), default=0),
            "distinct_left_x": len(self.pairs),
            "first_left_x_net": self.first_pair,
        }


def run(base: Path, split: str) -> None:
    """Compare activated rules and verify how many different placements work."""
    work = base / "prose" / "partners"
    refs = References(base, split)
    reuse = {names: Reuse() for names in COMPARISONS}
    novel = {rule: Placements() for rule in NOVEL}
    for p in panels(work, split):
        if p.one.width != 1:
            continue
        t = refs.recover(p)
        for (trial, control), stats in reuse.items():
            stats.add(t, p, trial, control)
        if p.votes["reciprocal"].column:
            for name, record in novel.items():
                f = p.choice(name)[0]
                if f == MISSING[0] or refs.followers.has(p.x, f):
                    raise ValueError("Not a novel placement")
                record.add(t, p.x, f)
    write_table(work / f"{split}.reuse.tsv", "trial control", reuse)
    write_table(
        work / f"{split}.novel-types.tsv",
        "rule",
        {(name,): value for name, value in novel.items()},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
