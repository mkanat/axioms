"""Count exact constructed prefixes and the shares of surviving tied paths."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import groupby
from operator import itemgetter
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import END, WORK
from ai.training.passages.scale.report import display
from ai.training.passages.scale.steps.run import WIDTH
from ai.training.passages.scale.ties import earned

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.passages.scale.ties import Scores

type Record = tuple[
    str, int, str, str, list[str], list[int], list[int], list[str], list[str]
]
type Panel = tuple[str, int, str]
HORIZONS = (1, 2, 3, WIDTH)


@dataclass
class Score:
    """Exact hits for one trajectory and the tied-path denominators."""

    n: Counter[str] = field(default_factory=Counter)
    hits: Counter[str] = field(default_factory=Counter)
    weighted: Scores = field(default_factory=lambda: defaultdict(Counter[int]))

    def add(self, record: Record, horizon: int) -> None:
        """Credit every eligible suffix, including early stops and abstentions."""
        doc, _, _, _, words, _, shares, reference, _ = record
        self.n[doc] += 1
        if words[:horizon] == reference[:horizon]:
            self.hits[doc] += 1
        denominator = shares[horizon - 1] if len(shares) >= horizon else 0
        self.weighted[doc][denominator] += 1

    def results(self, baseline: Score) -> tuple[str | int, ...]:
        """Condition on reference length. Compare greedy paths by document."""
        if self.n != baseline.n:
            raise ValueError("Mismatched prompt sets")
        rates = [
            Fraction(self.hits[doc] - baseline.hits[doc], n)
            for doc, n in self.n.items()
        ]
        return (
            self.n.total(),
            self.hits.total(),
            display(sum(earned(self.weighted).values(), Fraction())),
            display(100 * sum(rates, Fraction()) / len(rates)),
            sum(x > 0 for x in rates),
            sum(x == 0 for x in rates),
            sum(x < 0 for x in rates),
        )


def audited(root: Path, split: str) -> Iterator[Record]:
    """Verify every first-step training tie against the independent scan."""
    work = WORK / root.name / split
    full = str((root / "index/positions").stat().st_size // 4)
    checks: dict[tuple[str, int], int] = {}
    with (work / "scores.tsv").open(encoding="utf-8") as file:
        for line in file:
            row = line.split()
            if row[0] == "open" and row[1] == full:
                checks[(row[2], int(row[3]))] = int(row[16])
    with (work / "steps.jsonl").open(encoding="utf-8") as file:
        stream: Iterator[Record] = (json.loads(line) for line in file)
        for key, group in groupby(stream, key=itemgetter(0, 1)):
            records = list(group)
            if [r[2] for r in records] != ["train", "document", "shuffled"]:
                raise ValueError("Missing construction")
            for record in records:
                _, _, rule, _, words, ties, shares, truth, _ = record
                if truth != records[0][7] or len(words) != len(ties):
                    raise ValueError("Inconsistent reference or tie counts")
                if rule == "train":
                    signed = shares[0] if shares else -ties[0] if ties else 0
                    if checks.pop(key) != signed:
                        raise ValueError(f"First position differs from scan at {key}")
                yield record
    if checks:
        raise ValueError("Missing open trials")


def summarize(root: Path, split: str) -> None:
    """Include end, interior-only and all-alphabetic target windows."""
    scores: dict[Panel, Score] = defaultdict(Score)
    endings: dict[str, Counter[str]] = defaultdict(Counter)
    for record in audited(root, split):
        rule, stop, reference = record[2], record[3], record[7]
        endings[rule][stop] += 1
        for h in HORIZONS:
            if h <= len(reference):
                scores[("all", h, rule)].add(record, h)
                if END not in reference[:h]:
                    scores[("inside", h, rule)].add(record, h)
                if all(word.isalpha() for word in reference[:h]):
                    scores[("alpha", h, rule)].add(record, h)
    work = WORK / root.name / split
    with (work / "steps.tsv").open("w", encoding="utf-8") as output:
        print(
            "group",
            "positions",
            "rule",
            "n",
            "exact",
            "weighted",
            "macro_pp",
            "up",
            "equal",
            "down",
            sep="\t",
            file=output,
        )
        for key, score in sorted(scores.items()):
            baseline = scores[(key[0], key[1], "train")]
            print(*key, *score.results(baseline), sep="\t", file=output)
    with (work / "stop.tsv").open("w", encoding="utf-8") as output:
        stops = ("end", "empty", "cycle", "limit")
        print("rule", *stops, sep="\t", file=output)
        for rule, counts in endings.items():
            print(rule, *(counts[s] for s in stops), sep="\t", file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split)
