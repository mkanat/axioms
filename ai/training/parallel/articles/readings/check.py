"""Audit the blinded assignment, the delivered files and both judgment fields."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.blind import (
    FOLDER,
    METHODS,
    READERS,
    display,
    lines,
    parse,
    sample,
)

if TYPE_CHECKING:
    from ai.training.parallel.articles.blind import Item


class Reader(NamedTuple):
    """Keep the identity of an assigned reader apart from the completion label."""

    number: int
    token: str


class Question(NamedTuple):
    """One suggestion can represent several method labels."""

    methods: tuple[str, ...]
    first: Reader
    second: Reader


def packet(split: str, i: int) -> dict[str, list[str]]:
    """Read the actual delivered file for this assigned reader."""
    with (FOLDER / split / f"p{i}.jsonl").open(encoding="utf-8") as f:
        entries = [json.loads(line) for line in f]
    keyed: dict[str, list[str]] = {row[0]: row for row in entries}
    if len(keyed) != len(entries):
        raise ValueError("Repeated ticket in packet")
    return keyed


def verify(split: str, items: list[Item]) -> list[Question]:
    """Require each page to be seen at most once by any reader."""
    packets = [packet(split, i) for i in range(READERS)]
    mapping = json.loads((FOLDER / split / "map").read_text(encoding="utf-8"))
    source = lines(items, split)
    questions = []
    pages: set[str] = set()
    viewers: dict[tuple[str, str], set[int]] = defaultdict(set)
    duplicates = 0
    for item in items:
        if item.q.page in pages:
            raise ValueError("Repeated article")
        pages.add(item.q.page)
        context = item.previous(), display(item.q.start)
        assigned: set[int] = set()
        for y in dict.fromkeys(item.options.values()):
            methods = tuple(k for k in METHODS if item.options[k] == y)
            pair = []
            for _ in range(2):
                j, row, labels = next(source)
                key = row[0]
                if labels != methods or row != [key, *context, y] or j in assigned:
                    raise ValueError("Blinding failure")
                if packets[j].pop(key) != row or mapping.pop(key) != [j, list(labels)]:
                    raise ValueError("Changed assignment")
                if j in viewers[context]:
                    duplicates += 1
                viewers[context].add(j)
                assigned.add(j)
                pair.append(Reader(j, key))
            questions.append(Question(methods, pair[0], pair[1]))
    if next(source, None) is not None or any(packets) or mapping:
        raise ValueError("Unused assignments")
    print(
        len(pages),
        "pages",
        len(questions),
        "distinct proposals",
        duplicates,
        "redisplayed contexts",
    )
    return questions


def check(split: str, *, score: bool) -> None:
    """Include within-reader distributions and exact two-field agreement."""
    items = sample(split)
    questions = verify(split, items)
    if not score:
        return
    ratings = [parse(FOLDER / split / f"r{i}.tsv") for i in range(READERS)]
    agree = Counter()
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    by_ticket = {}
    for i, values in enumerate(ratings):
        freqs = Counter(x for x, _ in values.values())
        print(
            "reader",
            i,
            len(values),
            *(freqs[k] for k in (0, 1, 2)),
            sum(c for _, c in values.values()),
        )
    for q in questions:
        a, b = (ratings[x.number].pop(x.token) for x in (q.first, q.second))
        by_ticket[q.first] = a, b
        agree["flow"] += a[0] == b[0]
        agree["conflict"] += a[1] == b[1]
        agree["joint"] += a == b
        agree["opposite_flow"] += abs(a[0] - b[0]) == 2
        for k in q.methods:
            counts[k]["all"] += 1
            counts[k]["two_good"] += a == b == (2, 0)
            counts[k]["two_bad"] += a[0] == b[0] == 0
            counts[k]["both_conflict"] += a[1] == b[1] == 1
            counts[k]["any_conflict"] += max(a[1], b[1])
    if any(ratings) or any(s["all"] != len(items) for s in counts.values()):
        raise ValueError("Unused response or missing page")
    print(agree)
    for k in METHODS:
        print(k, dict(counts[k]))
    without_recovery(items, questions, by_ticket)


def without_recovery(
    items: list[Item],
    questions: list[Question],
    answers: dict[Reader, tuple[tuple[int, int], tuple[int, int]]],
) -> None:
    """Post hoc, compare readings where no method reproduced the author."""
    stream = iter(questions)
    pairs: dict[str, Counter[int]] = defaultdict(Counter)
    counts = Counter()
    n = 0
    for item in items:
        options = list(dict.fromkeys(item.options.values()))
        page = [next(stream) for _ in options]
        if any("author" in q.methods and len(q.methods) > 1 for q in page):
            continue
        n += 1
        sums: dict[str, int] = {}
        for q in page:
            a, b = answers[q.first]
            for k in q.methods:
                sums[k] = a[0] + b[0]
                counts[k] += a == b == (2, 0)
        for k in ("single", "whole12", "author"):
            x, y = sums["agreement"], sums[k]
            pairs[k][(x > y) - (x < y)] += 1
    if next(stream, None) is not None:
        raise ValueError("Unaccounted question")
    print("no exact recovery", n, dict(counts))
    for k, values in pairs.items():
        print("agreement", k, *(values[d] for d in (1, 0, -1)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    cli.add_argument("--score", action="store_true")
    args = cli.parse_args()
    check(args.split, score=args.score)
