"""Measure how often the actual suggestions are new, including all wrong ones."""

from __future__ import annotations

import argparse
import json
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.answers import Screening
from ai.training.parallel.articles.evaluate import units
from ai.training.parallel.articles.forecast import folded
from ai.training.parallel.articles.origins import LIMIT, OUT
from ai.training.parallel.articles.words.run import scan, verify

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.evaluate import Unit

SHORT = (
    "copy",
    "reuse",
    "single",
    "agreement",
    "two",
    "whole12",
    "greedy12",
    "confirmed",
    "together",
)
WHOLE = ("origin_moved", "vote_copy", "vote_both")


def proposed(unit: Unit) -> Iterator[tuple[str, Row]]:
    """Retain the full active set, including misses with no output."""
    for name in SHORT:
        yield name, unit.short[name]
    for name in WHOLE:
        yield name, unit.whole[name]


def prepare(split: str, screen: Screening) -> set[str]:
    """Ask the same punctuation-free question about all proposed continuations."""
    phrases = set()
    for unit in units(split):
        if unit.retained(screen):
            for _, answer in proposed(unit):
                words = lexical(answer)
                if len(words) >= 2:
                    phrases.add(" ".join(words))
    ordered = sorted(phrases)
    with tempfile.TemporaryDirectory(dir=OUT) as directory:
        hits = scan(ordered, shards(), Path(directory))
        verify(ordered, hits, Articles("train"))
        with hits.open(encoding="ascii") as f:
            return {w for w, r in zip(ordered, f, strict=True) if int(r) >= 0}


@dataclass
class Counts:
    """Keep exact successes and all false suggestions in the denominator."""

    totals: Counter[str] = field(default_factory=Counter)
    pages: set[str] = field(default_factory=set)
    wins: set[str] = field(default_factory=set)
    distinct: set[str] = field(default_factory=set)

    def add(self, unit: Unit, name: str, answer: Row, known: set[str]) -> None:
        """Exclude any sequence seen within one earlier paragraph."""
        self.totals["requests"] += 1
        words = lexical(answer)
        if len(words) < 2:
            return
        self.totals["multiword"] += 1
        phrase = " ".join(words)
        absent = phrase not in known
        self.totals["absent_train"] += absent
        padded = " " + phrase + " "
        if any(padded in x for x in unit.record.prior()):
            return
        self.totals["absent_visible"] += 1
        if not absent:
            return
        self.totals["novel"] += 1
        self.distinct.add(phrase)
        page = unit.record.prompt.page
        self.pages.add(page)
        full = folded(unit.record.whole())
        ref = full if name in WHOLE else full[:LIMIT]
        if ref == answer:
            self.totals["correct"] += 1
            self.wins.add(page)

    def summary(self) -> dict[str, int]:
        """Use explicit zeros even if a method supplies no new answers at all."""
        names = (
            "requests",
            "multiword",
            "absent_train",
            "absent_visible",
            "novel",
            "correct",
        )
        return {
            **{k: self.totals[k] for k in names},
            "distinct": len(self.distinct),
            "pages": len(self.pages),
            "correct_pages": len(self.wins),
        }


def report(split: str) -> None:
    """Check both directions agree on every count of new exact matches."""
    screen = Screening.read(split)
    known = prepare(split, screen)
    totals: dict[str, Counts] = defaultdict(Counts)
    for unit in units(split):
        if unit.retained(screen):
            for name, value in proposed(unit):
                totals[name].add(unit, name, value, known)
    expected = json.loads((OUT / f"{split}.report.json").read_text(encoding="utf-8"))
    results = {}
    for name, values in totals.items():
        section, metric = (
            ("new_whole", "complete") if name in WHOLE else ("novel", "exact")
        )
        record = values.summary()
        if record["correct"] != expected[section]["hits"][metric][name]:
            raise ValueError("Novelty mismatch")
        if record["novel"] and name in {"copy", "vote_copy", "whole12"}:
            raise ValueError("A literal source was missed")
        print(name, record)
        results[name] = record
    (OUT / f"{split}.issued.json").write_text(
        json.dumps(results, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    report(cli.parse_args().split)
