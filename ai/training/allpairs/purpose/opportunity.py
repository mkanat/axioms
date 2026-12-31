"""Exploratory training-only check, matching the availability of B decisions."""

from __future__ import annotations

from collections import Counter
from random import Random

from ai.training.allpairs.questions.observe import QUESTIONS, decisions

from .route import SEEDS, SIZES, inputs, matrix, select, triples


def score(
    cards: list[int], answers: list[list[int]], rows: list[list[int]]
) -> list[int]:
    """Return one recovery indicator per query and count all strict answers."""
    deck = [rows[i] for i in cards]
    labels = [answers[i] for i in cards]
    return [
        *(int(select([a[q] for a in labels], deck) == q) for q in QUESTIONS),
        sum(sum(map(abs, a)) for a in labels),
    ]


def match(order: list[int], split: list[int], masks: list[bytes]) -> list[int]:
    """Take a prefix within each group, preserving each group's size."""
    need = Counter(masks[i] for i in split)
    matched = []
    for i in order:
        if need[masks[i]]:
            matched.append(i)
            need[masks[i]] -= 1
            if len(matched) == len(split):
                break
    if Counter(masks[i] for i in split) != Counter(masks[i] for i in matched):
        raise ValueError("Different decision opportunities")
    return matched


def main() -> None:  # ruff: ignore[too-many-locals]
    """Resample within each exact set of active comparisons."""
    words, _, pairs, _ = inputs()
    n = len(words)
    a, b = matrix(n, 0), matrix(n, 1)
    cells = list(triples(pairs, n))
    rows = [decisions(b, i, j) for i, j in cells]
    masks = [bytes(map(abs, row)) for row in rows]
    labels = [decisions(a, i, j) for i, j in cells]
    balance = [min(row.count(1), row.count(-1)) for row in rows]
    report: Counter[str] = Counter()
    for seed in SEEDS:
        order = list(range(len(rows)))
        Random(seed).shuffle(order)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        split = sorted(order, key=balance.__getitem__, reverse=True)[: max(SIZES)]
        matched = match(order, split, masks)
        report["sharedCards"] += len(set(split) & set(matched))
        x, y = score(split, labels, rows), score(matched, labels, rows)
        report["splitStrict"] += x[-1]
        report["matchedStrict"] += y[-1]
        names = ("neither", "matchedOnly", "splitOnly", "both")
        for left, right in zip(x[:-1], y[:-1], strict=True):
            report[names[2 * left + right]] += 1
    print("exact B mask", sorted(report.items()))


if __name__ == "__main__":
    main()
