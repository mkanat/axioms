"""Verify saved writer inputs, score against source words and aggregate by page."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.corpus.revisions.prepare import DEST
from ai.training.corpus.revisions.verify import DATES, period
from ai.training.revisions.locations import interval, replay
from ai.training.revisions.locations.write import METHODS, SCOPE, base

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.locations.score import Reply
    from ai.training.revisions.locations.write import Task

type Totals = dict[tuple[str, str, str], Counter[str]]
type Options = dict[str, int]
type Batch = tuple[Task, list[Reply]]
type Control = dict[str, str]
COMPARISONS = (
    ("last", "seed"),
    ("last", "one"),
    ("last", "two"),
    ("last", "forward"),
    ("last", "backward"),
    ("last", "sides"),
    ("last", "ordinal"),
    ("ordinal", "seed"),
    ("ordinal", "triple"),
    ("interval", "ordinal"),
    ("interval", "local_one"),
    ("count_first", "ordinal"),
    ("count_first", "interval"),
    ("count_first", "position_first"),
    ("count_first", "mutual"),
    ("interval", "reverse"),
)
NAMES = tuple(
    "local_" + key if key.startswith(("one", "two")) else key
    for key in interval.METHODS
)


@lru_cache(maxsize=50000)
def digest(label: str, value: str) -> int:
    """Use the first eight digest bytes to reproduce sampling and marker selection."""
    return int(
        hashlib.sha256(f"revisions/{label}/{value}".encode()).hexdigest()[:16], 16
    )


def hidden(word: str) -> bool:
    """Recover the low three bits of the first byte."""
    return ((digest("mask", word.casefold()) >> 56) & 7) == 0


def check_words(item: Task, x: list[str], y: list[str]) -> None:
    """Check opacity, equal spellings and distinct IDs at every visible position."""
    ids: dict[str, int] = {}
    for mass, expected in zip(chain(x, y), chain(item.x, item.y), strict=True):
        value = 0 if hidden(mass) else ids.setdefault(mass, len(ids) + 1)
        if value != expected:
            raise ValueError("Wrong masking or local numbering")
    for pairs, radius in ((item.seeds, 0), (item.triples, 1)):
        for a, b in pairs:
            left = item.x[a - radius : a + radius + 1]
            right = item.y[b - radius : b + radius + 1]
            if not all(left) or left != right or len(left) != 2 * radius + 1:
                raise ValueError("Invalid visible origin")


def check_sample(reply: Reply, expected: Control) -> None:
    """Recover the original projections from the earlier independent writer."""
    keys = (
        "old",
        "at",
        "new",
        "strict",
        "start",
        "end",
        "triple_near",
        "triple_agree",
        "word_near",
        "word_agree",
    )
    values = (*reply[:4], *reply.proposals[:4], *reply.proposals[6:8])
    if tuple(int(expected[k]) for k in keys) != values:
        raise ValueError("Original location experiment disagrees")


class Inputs(NamedTuple):
    """Three writer outputs in independent question order."""

    main: Iterator[Batch]
    other: Iterator[interval.Decision]
    pilot: Iterator[Control]


def offers(streams: Inputs, replies: list[Reply], p: int, *, sampled: bool) -> Options:
    """Select a single earlier position without using the later answers."""
    result: Options = {}
    for reply in replies:
        choice = next(streams.other)
        if (choice.old, choice.at, choice.new) != reply[:3] or choice.positions[
            :2
        ] != reply.proposals[4:6]:
            raise ValueError("Interval writer disagrees on ordinal or coordinate")
        if sampled:
            check_sample(reply, next(streams.pilot))
        if reply.at == p:
            result.update(zip(METHODS, reply.proposals, strict=True))
            result.update(zip(NAMES, choice.positions, strict=True))
    if not result:
        raise ValueError("No requested forecast")
    return result


class Answer(NamedTuple):
    """A single independently scored question."""

    category: str
    methods: Options
    hits: set[str]


class Article(NamedTuple):
    """Rows of a single page and their first global address."""

    start: int
    rows: list[list[str]]


def examine(
    original: Article,
    comparison: Article,
    streams: Inputs,
    *,
    first: bool,
    sampled: bool,
) -> Iterator[Answer]:
    """Find unique concealed spellings in the earlier article before checking answers."""
    old, x = original
    new, y = comparison
    counts = Counter(chain.from_iterable(x))
    for i, earlier in enumerate(x[:1] if first else x):
        queries = tuple(
            p
            for p, word in enumerate(earlier)
            if counts[word] == 1 and word.isalpha() and hidden(word)
        )
        if not queries:
            continue
        task, replies = next(streams.main)
        if (
            task.old != old + i
            or task.queries != queries
            or tuple(r.at for r in replies) != queries
        ):
            raise ValueError("Changed earlier panel")
        if any((r.new, r.old) != (task.new, task.old) for r in replies):
            raise ValueError("Wrong response identity")
        if (first and task.new != new) or (
            task.new != -1 and not new <= task.new < new + len(y)
        ):
            raise ValueError("Partner from another page or position")
        later = y[task.new - new] if task.new != -1 else []
        check_words(task, earlier, later)
        p = min(queries, key=lambda t: digest("marker", earlier[t]))
        choices = offers(streams, replies, p, sampled=sampled)
        if min(choices.values()) < -1 or max(choices.values()) >= len(later):
            raise ValueError("Invalid answer outside the assigned paragraph")
        hits = {
            method for method, q in choices.items() if q >= 0 and later[q] == earlier[p]
        }
        kind = (
            "unassigned"
            if task.new == -1
            else "same"
            if earlier == later
            else "different"
        )
        yield Answer(kind, choices, hits)


def page(totals: Totals, group: str, answers: list[Answer]) -> None:
    """Compare positions on each page before counting affected pages."""
    if not answers:
        return
    for a, b in COMPARISONS:
        n = totals[(group, a, b)]
        wins = sum(a in ans.hits and b not in ans.hits for ans in answers)
        losses = sum(b in ans.hits and a not in ans.hits for ans in answers)
        n["questions"] += len(answers)
        n["correct"] += sum(a in ans.hits for ans in answers)
        n["gain"] += wins
        n["loss"] += losses
        n["pages"] += 1
        n["up"] += wins > losses
        n["down"] += wins < losses
        n["mixed"] += bool(wins and losses)


def verify(work: Path, attempts: Counter[str], hits: Counter[str]) -> None:
    """Require exact agreement with every headline count in the primary files."""
    for original, filename in ((True, "scores.tsv"), (False, "interval-scores.tsv")):
        with (work / filename).open(encoding="ascii") as source:
            for row in csv.DictReader(source, delimiter="\t"):
                if row["sample"] != "all":
                    continue
                key = row["method"]
                if original:
                    count, successes = int(row["offer"]), int(row["hit"])
                else:
                    key = NAMES[interval.METHODS.index(key)]
                    count, successes = int(row["issued"]), int(row["correct"])
                if (attempts[key], hits[key]) != (count, successes):
                    raise ValueError(("Wrong aggregate", key))


def aggregate(split: str, scope: str, streams: Inputs) -> None:
    """Reconstruct shared articles from the independently joined date table."""
    old = Articles(split)
    by_id = {key: k for k, key in enumerate(old.ids)}
    totals: Totals = defaultdict(Counter)
    attempts: Counter[str] = Counter()
    hits: Counter[str] = Counter()
    with (
        Paragraphs(split) as later,
        (DEST / f"{split}.dates.tsv").open(encoding="ascii") as dates,
    ):
        for i, line in enumerate(dates):
            marker, revision, day = line.split()
            sample = digest("page-check", marker) % 8 == 0
            if scope == "pilot" and not sample:
                continue
            page_info = later.page(i)
            if (int(marker), int(revision)) != page_info[:2]:
                raise ValueError("Wrong date assignment")
            if page_info.first == page_info.stop or page_info.page not in by_id:
                continue
            earlier = old.at(by_id[page_info.page])
            x = [p.split() for p in old.paragraphs(earlier)]
            y = [later.text(j).split() for j in range(page_info.first, page_info.stop)]
            answers = list(
                examine(
                    Article(earlier.first, x),
                    Article(page_info.first, y),
                    streams,
                    first=scope == "leads",
                    sampled=sample and scope != "leads",
                )
            )
            for ans in answers:
                attempts.update(k for k, q in ans.methods.items() if q >= 0)
                hits.update(ans.hits)
            page(totals, "all", answers)
            page(totals, DATES[period(day)], answers)
            for kind in {ans.category for ans in answers}:
                page(totals, kind, [ans for ans in answers if ans.category == kind])
    if (
        next(streams.main, None)
        or next(streams.other, None)
        or (scope != "leads" and next(streams.pilot, None))
    ):
        raise ValueError("Unused writer output")
    verify(base(split, scope), attempts, hits)
    with (base(split, scope) / "pages.tsv").open("w", encoding="ascii") as out:
        names = tuple(totals[("all", "last", "seed")])
        print("sample", "method", "reference", *names, sep="\t", file=out)
        for key, counts in sorted(totals.items()):
            print(*key, *(counts[k] for k in names), sep="\t", file=out)


def run(split: str, scope: str) -> None:
    """Compare all decisions with source and sample records."""
    work = base(split, scope)
    with (DEST / f"{split}.locations.tsv").open(encoding="ascii") as control:
        inputs = Inputs(
            replay.checked(work),
            interval.read(work),
            csv.DictReader(control, delimiter="\t"),
        )
        aggregate(split, scope, inputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    run(args.split, args.scope)
