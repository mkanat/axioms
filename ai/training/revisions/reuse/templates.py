"""Audit the effect of repeating introductions, expressions and surroundings."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.audit import values
from ai.training.revisions.reuse.background import key
from ai.training.revisions.reuse.exchange import changes, columns, tokens
from ai.training.revisions.reuse.issue import folder, shards
from ai.training.revisions.reuse.measure import Match
from ai.training.revisions.reuse.reading import prepare
from ai.training.revisions.reuse.reveal import joined
from ai.training.revisions.reuse.score import table
from ai.training.revisions.reuse.writer import rewrite

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.reuse.exchange import Words
    from ai.training.revisions.reuse.issue import Written
    from ai.training.revisions.reuse.reveal import Outcome
    from ai.training.revisions.reuse.score import Row


class Case(NamedTuple):
    """One page's first question in a particular assessment."""

    page: int
    exchange: tuple[Words, Words]
    frame: tuple[Words, Words]
    score: int


def one(record: Written, x: Words, y: Words, score: int) -> Case:
    """Locate the introduction's earliest instance of this exact change."""
    head = record.article.head
    origin = next(c for c in changes(head.passage) if c.x == x and c.y == y)
    left, right = columns(head.passage.old, origin.i, len(x))
    return Case(head.page, (x, y), (left[:2], right[:2]), score)


def cases(record: Written, truth: Outcome) -> Iterator[tuple[str, Case]]:
    """Take one whole paragraph and one opposed pair of uses per article."""
    old = record.article.following
    for i, draft in record.proposals.items():
        proposed = draft.assignments["signed"]
        change = next(
            (a for a, s in zip(draft.offers, proposed, strict=True) if a.x != s), None
        )
        if change is None:
            continue
        text = key(rewrite(tokens(old[i]), draft.offers, proposed))
        if text == old[i]:
            continue
        net = Match(old, truth.body, paired=False).score({i: text}).net
        yield "row", one(record, change.x, change.y, net)
        break
    for item in prepare(record, truth):
        if item.truth.count("1") == 1:
            d = item.program if item.truth == "10" else -item.program
            yield "choice", one(record, item.x, item.y, int(d > 0) - int(d < 0))
            break


def checks(task: str, items: list[Case]) -> Iterator[Row]:
    """Replay the same outcomes after limiting repeated exchanges and contexts."""
    items.sort(key=lambda x: sha256(f"reuse/templates/{x.page}".encode()).digest())
    if len({x.page for x in items}) != len(items):
        raise ValueError("Multiple questions for one article")
    expressions = Counter(i.exchange for i in items)
    frames = Counter(i.frame for i in items)
    for name in (
        "all",
        "one_exchange",
        "one_frame",
        "one_each",
        "unique_exchange",
        "unique_frame",
        "unique_both",
    ):
        counts: Counter[int] = Counter()
        seen_x = set()
        seen_f = set()
        for item in items:
            x, f = item.exchange, item.frame
            if name in {"one_exchange", "one_each"} and x in seen_x:
                continue
            if name in {"one_frame", "one_each"} and f in seen_f:
                continue
            if name in {"unique_exchange", "unique_both"} and expressions[x] > 1:
                continue
            if name in {"unique_frame", "unique_both"} and frames[f] > 1:
                continue
            seen_x.add(x)
            seen_f.add(f)
            counts[item.score] += 1
        yield task, name, counts.total(), counts[1], counts[0], counts[-1]


def run(sample: str) -> None:
    """Verify the unscreened results match the frozen scoring programs."""
    work = folder(sample, paired=False)
    groups: dict[str, list[Case]] = {"row": [], "choice": []}
    for record, truth in joined(work, shards(sample), paired=False):
        if record.proposals:
            for task, item in cases(record, truth):
                groups[task].append(item)
    path = work / "templates.tsv"
    table(
        path,
        "task screen pages win tie lose",
        (r for task, v in groups.items() for r in checks(task, v)),
    )
    baseline = values(
        work / "influence.blind.tsv",
        "up down",
        {"screen": "all_first", "method": "signed", "other": "copy"},
    )
    if baseline != values(path, "win lose", {"task": "row", "screen": "all"}):
        raise ValueError("First paragraphs changed")
    if values(work / "rows.tsv", "pages", {"period": "all", "rule": "signed"}) != [
        len(groups["row"])
    ]:
        raise ValueError("Page count changed")
    contrast = values(
        work / "choices.tsv", "win tie lose", {"group": "first", "rule": "difference"}
    )
    if contrast != values(path, "win tie lose", {"task": "choice", "screen": "all"}):
        raise ValueError("Different two-use comparison")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=("dev", "test", "reserve"))
    run(parser.parse_args().sample)
