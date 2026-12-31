"""Blind readers to all other results for each changed topic, then score order."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.beyond.order import (
    ARMS,
    AUTHORS,
    FOLDER,
    ORDERS,
    previous_sentences,
    rows,
)
from ai.training.beyond.recheck import near
from ai.training.beyond.score import (
    assign,
    changed,
    compare,
    evaluate,
    question,
    ratings,
    register,
    reuse,
)
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from ai.training.beyond.score import Rows, Scores
    from ai.training.beyond.study import Record

type Grouped = dict[str, dict[str, str]]
type Displays = dict[str, str]
BATCHES = 8


def groups(records: Rows) -> tuple[Grouped, Grouped]:
    """Allow at most one display per changed topic in any reader's batch."""
    whole: Grouped = defaultdict(dict)
    match: Grouped = defaultdict(dict)
    for group in records.values():
        for a, b in zip(group[::2], group[1::2], strict=True):
            for word, r in zip(changed(a, b), (a, b), strict=True):
                register(whole[word], r.display)
            register(match[a.case.rsplit("/", 2)[0]], question(a, b).text)
    return whole, match


def batches(grouped: Grouped, n: int = BATCHES) -> list[Displays]:
    """Randomize displays within topic by hash and spread them across readers."""
    result: list[Displays] = [{} for _ in range(n)]
    for topic, values in sorted(grouped.items()):
        if len(values) > n:
            raise ValueError(f"Cannot separate topics for {topic}")
        offset = int(key(topic), 16)
        for j, tag in enumerate(sorted(values)):
            register(result[(offset + j) % n], values[tag])
    return result


def readings(name: str, grouped: Grouped, *, blind: bool, n: int = BATCHES) -> Scores:
    """Prepare the two tasks independently and check against exact text."""
    tasks = batches(grouped, n)
    expected = {tag: text for batch in tasks for tag, text in batch.items()}
    if len(expected) != sum(map(len, tasks)):
        raise ValueError("Duplicate displays across batches")
    if blind:
        print(name, len(expected), list(map(len, tasks)))
        for j, batch in enumerate(tasks):
            (FOLDER / f"{name}{j}.tsv").write_text(
                "".join(f"{k}\t{batch[k]}\n" for k in sorted(batch)), encoding="utf-8"
            )
        return {}
    return ratings(f"order-{name}", expected)


def counts(items: list[Record], match: Scores, whole: Scores) -> Counter[str]:
    """Check eligibility, including the stricter spelling control."""
    total = assign(items, match, whole)
    for a, b in zip(items[::2], items[1::2], strict=True):
        text, answer = question(a, b)
        if not text or near(a, b):
            continue
        total["screened"] += 1
        if match[key(text)] == (answer, answer):
            total["screened right"] += 1
            total["screened joint"] += sum(
                whole[key(r.display)] == ("11111", "11111") for r in (a, b)
            )
    return total


def report(records: Rows, match: Scores, whole: Scores) -> None:
    """Show the common first sentence and changes to its continuation."""
    previous = previous_sentences()
    excluded = {
        r.case.rsplit("/", 2)[0]
        for items in records.values()
        for r in items
        if r.first in previous or r.second in previous
    }
    for group in ("total", *ORDERS, *AUTHORS, "fresh"):
        subset = {
            arm: [
                r
                for r in items
                if group == "total"
                or group in r.case.split("/")
                or (group == "fresh" and r.case.rsplit("/", 2)[0] not in excluded)
            ]
            for arm, items in records.items()
        }
        for arm, items in subset.items():
            print(group, arm, dict(evaluate(items, whole)), reuse(items))
            print("match", dict(counts(items, match, whole)))
            if arm != "books":
                print("paired", compare(subset["books"], items, whole))


def order_effect(records: Rows, match: Scores, whole: Scores) -> None:
    """Count changes in origin, passage and match status on the same topics."""
    for arm in ARMS:
        early = [r for r in records[arm] if "/early/" in r.case]
        late = [r for r in records[arm] if "/late/" in r.case]
        changed_origin: Counter[str] = Counter()
        for j, (a, b) in enumerate(zip(early, late, strict=True)):
            word = changed(a, early[j ^ 1])[0]
            u, v = a.x == word, b.x == word
            changed_origin[f"topic {int(u)}{int(v)}"] += 1
            changed_origin["same origin"] += a.x == b.x
            if a.second and b.second:
                changed_origin["shared"] += 1
                changed_origin["same first"] += a.first == b.first
                changed_origin["same second"] += a.second == b.second
        for j in range(0, len(early), 2):
            u, v = (
                assign(items[j : j + 2], match, whole)["right"]
                for items in (early, late)
            )
            changed_origin[f"right {u}{v}"] += 1
        print("order", arm, dict(changed_origin), compare(early, late, whole))


def main(*, blind: bool) -> None:
    """Check the correspondence of all displays and the written ratings."""
    records = rows()
    passages, assignments = groups(records)
    whole = readings("whole", passages, blind=blind)
    match = readings("match", assignments, blind=blind)
    if not blind:
        report(records, match, whole)
        order_effect(records, match, whole)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    main(blind=parser.parse_args().blind)
