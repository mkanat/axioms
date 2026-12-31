"""Rebuild the selected training paths and audit the dense comparison tables."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import OUT, PRIMARY, panels, rules, source
from ai.training.editions.discover.measure import cards, exchange
from ai.training.editions.discover.measure import read as ranks
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.discover.trace import Rule, importance, partners

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.editions.discover.common import Words
    from ai.training.editions.discover.measure import Card, Rank


def alignments(key: str) -> None:
    """Check every recovered path and the requirement of two narrow origins."""
    train = OUT / key / "train"
    a, b = source(train, key)
    n, m = (Counter(w for s in rows for w in set(s)) for rows in (a, b))
    narrow = {w for w, f in (n | m).items() if f * 32 <= max(len(a), len(b))}
    weights = importance(a, b)
    for stage, method in (("first", "literal"), ("second", "edge"), ("third", "again")):
        links = set() if method == "literal" else read(train / (method + ".words"))
        rule = Rule(method, links, *weights)
        verified = 0
        for i, j, used in associations(train / (stage + ".rows")):
            x, y = a[i], b[j]
            if rule.compare(x, y).path != used:
                raise ValueError(f"{key} {stage} {i} {j} wrong path")
            marks = [(x[k], y[t]) for k, t in used if x[k] in narrow and y[t] in narrow]
            if min(len({m[s] for m in marks}) for s in (0, 1)) < 2:
                raise ValueError("Insufficient distinct narrow origins")
            verified += 1
        print(key, stage, verified, "paths", flush=True)


def all_candidates(
    place: Path,
    rule: Rule,
    text: tuple[Words, list[Words]],
    records: list[Card],
    answer: Rank,
) -> None:
    """Verify raw totals for every candidate plus exact ranks globally and locally."""
    a, b = text
    i = answer.query
    n = len(b)
    with (place / (rule.name + ".bin")).open("rb") as f:
        f.seek(2 * n * i)
        stored = array("H", f.read(2 * n))
    attempts = [rule.compare(a, y) for y in b]
    if list(stored) != [v.score for v in attempts]:
        raise ValueError("A candidate score disagrees")
    values = [Fraction(v.score, v.total) for v in attempts]
    gold = values[answer.answer]
    rival = [
        values[t.right]
        for t in records
        if (t.book, t.chapter) == (records[i].book, records[i].chapter)
    ]
    if (answer.ahead, answer.equal) != (
        sum(v > gold for v in values),
        values.count(gold),
    ):
        raise ValueError("Score order mismatch")
    if (answer.near_ahead, answer.near_equal) != (
        sum(v > gold for v in rival),
        rival.count(gold),
    ):
        raise ValueError("Chapter order mismatch")
    best = max(values)
    first = values.index(best) if values.count(best) == 1 else -1
    if first != answer.first:
        raise ValueError("Winning row mismatch")


def row_checks(
    rule: Rule, x: Words, targets: list[Words], answer: Rank, rival: int
) -> None:
    """Replay the intended, winning and exchanged rows from their text."""
    gold = rule.compare(x, targets[answer.answer])
    if (gold.score, gold.total) != (answer.num, answer.den):
        raise ValueError("Intended row mismatch")
    if answer.first >= 0:
        winner = rule.compare(x, targets[answer.first])
        if (winner.score, winner.total) != (answer.best, answer.total):
            raise ValueError("Winner score mismatch")
    if rival >= 0:
        opposite = rule.compare(x, targets[rival])
        if (opposite.score, opposite.total) != (answer.rival, answer.other):
            raise ValueError("Exchange score mismatch")


def verify(key: str, split: str, panel: str) -> None:
    """Check all retained rules at independent closed-form observations."""
    train = OUT / key / "train"
    place = OUT / key / split / panel
    weights = importance(*source(train, key))
    a, b = source(place, key)
    records = cards(key, split, panel)
    rivals = exchange(records)
    n = 0
    for j, method in enumerate(rules(key, panel)):
        rule = Rule(method, partners(train, place, method), *weights)
        results = ranks(place / (method + ".ranks"), records)
        # One complete, regularly spaced query per rule. Check every reference
        # and every top candidate for the four main comparisons.
        i = (97 + j * 7919) % len(records)
        all_candidates(place, rule, (a[i], b), records, results[i])
        step = (
            1
            if method in {"gap_either", "topic_either", "edge_either", "literal"}
            else 61
        )
        for i in range(j % step, len(records), step):
            other = -1 if rivals[i] < 0 else records[rivals[i]].right
            row_checks(rule, a[i], b, results[i], other)
            n += 1
    print(
        key,
        split,
        panel,
        n,
        "queries",
        len(rules(key, panel)),
        "complete rows",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["train", "dev", "test"])
    parser.add_argument("pair", nargs="*", default=[PRIMARY])
    args = parser.parse_args()
    for k in args.pair:
        if args.split == "train":
            alignments(k)
        else:
            for p in panels(k):
                verify(k, args.split, p)
