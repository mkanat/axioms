"""Read and write the token premises in the comparison audit's CSV format."""

from __future__ import annotations

import csv
from itertools import combinations
from typing import TYPE_CHECKING

from ai.inference.experiments.behavior.failed.judgments.words import WORDS
from ai.inference.experiments.compression.tokens.basis import Fact, reduce_facts
from ai.inference.tools.audit.audit import FIELDS, read_csv

if TYPE_CHECKING:
    from pathlib import Path

    from ai.inference.experiments.compression.tokens.basis import Basis

PAIRS = tuple(combinations(WORDS, 2))
INDEX = {frozenset(p): i for i, p in enumerate(PAIRS)}


def write_premises(path: Path, basis: Basis) -> None:
    """Save only identified questions and answers, in fixed question order."""
    if basis.n != len(WORDS):
        raise ValueError("Expected the 15-word catalog")
    entries = []
    for f in basis.facts:
        i, j = sorted((f.first, f.second))
        a, b = PAIRS[i]
        c, d = PAIRS[j]
        anchor = a if a in {c, d} else b
        left = b if anchor == a else a
        right = d if anchor == c else c
        answer = "equal" if f.equal else "left" if f.first == i else "right"
        entries.append((anchor, left, right, answer))
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(sorted(entries))


def read_premises(path: Path) -> Basis:
    """Build the consequences from named token comparisons alone."""
    facts = []
    for row in read_csv(path):
        if row.prediction or not row.entities().issubset(WORDS):
            raise ValueError("Expected only judgments among the 15 tokens")
        first, second = row.pairs(local=False)
        i, j = INDEX[frozenset(first)], INDEX[frozenset(second)]
        if row.answer == "right":
            i, j = j, i
        facts.append(Fact(i, j, equal=row.answer == "equal"))
    return reduce_facts(len(WORDS), facts)
