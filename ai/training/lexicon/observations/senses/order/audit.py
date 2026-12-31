"""Independently enumerate every word order on a sample of actual probes."""

from __future__ import annotations

import struct
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from typing import TYPE_CHECKING

from ai.training.lexicon.observations.senses.cases import digest
from ai.training.lexicon.observations.senses.fresh import ORDER
from ai.training.lexicon.observations.senses.order.measure import read
from ai.training.lexicon.observations.senses.training import TRAIN, numbers

if TYPE_CHECKING:
    from ai.training.lexicon.observations.senses.order.measure import Answer


def check(words: list[int], answer: Answer, mask: int, rows: bytes) -> int:
    """Evaluate literal permutations, keeping only word placements that occur."""
    slots = tuple(i for i in range(12) if (mask >> i) & 1)
    pairs = list(combinations(slots, 2))
    visible = {words[i] for i in slots}
    singles: set[tuple[int, int]] = set()
    joint: set[tuple[int, int, int, int]] = set()
    for row in struct.iter_unpack("=12I", rows):
        seen = [p for p in slots if row[p] in visible]
        singles.update((p, row[p]) for p in seen)
        joint.update((p, q, row[p], row[q]) for p, q in combinations(seen, 2))
    draws: Counter[str] = Counter()
    scored: Counter[str] = Counter()
    single: Counter[str] = Counter()
    for order in permutations(slots):
        assignment = dict(zip(slots, (words[p] for p in order), strict=True))
        support = sum((i, j, assignment[i], assignment[j]) in joint for i, j in pairs)
        once = sum((i, assignment[i]) in singles for i in slots)
        names = ["any"]
        if slots == order:
            names.append("signed")
        if all((i < 6) == (j < 6) for i, j in zip(slots, order, strict=True)):
            names.append("side")
        if all(i in {j, 11 - j} for i, j in zip(slots, order, strict=True)):
            names.append("distance")
        for name in names:
            draws[name] += 1
            scored[name] += support
            single[name] += once
    for name, item in answer.scores.items():
        if item.joint != Fraction(
            scored[name], draws[name] * len(pairs)
        ) or item.single != Fraction(single[name], draws[name] * len(slots)):
            raise ValueError("Permutation counts disagree")
    return draws["any"]


def run() -> None:
    """Keep a small spread of slot counts and repeat each complete average."""
    results = read()
    starts = numbers(TRAIN / "records.bin", "Q")
    with (ORDER / "questions.tsv").open(encoding="ascii") as f:
        data = {int(r.split()[0]): list(map(int, r.split()[1:])) for r in f}
    count: Counter[int] = Counter()
    total = 0
    with (TRAIN / "positions.bin").open("rb") as f:
        for q in sorted(data, key=lambda q: digest("order audit", q)):
            w, mask, *words = data[q]
            size = mask.bit_count()
            if size > 6 or count[size] >= 5:
                continue
            f.seek(starts[w] * 48)
            rows = f.read((starts[w + 1] - starts[w]) * 48)
            total += check(words, results[q], mask, rows)
            count[size] += 1
    print(
        "queries",
        sum(count.values()),
        "permutations",
        total,
        "by slots",
        sorted(count.items()),
    )


if __name__ == "__main__":
    run()
