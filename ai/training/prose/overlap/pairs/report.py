"""Rank interior orders and matched assignments over observed signed positions."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import UNAVAILABLE, numbers
from ai.training.prose.overlap.pairs.audit import FIELDS, complete, read
from ai.training.prose.overlap.pairs.compare import (
    ACROSS,
    NAMES,
    Choice,
    Ranking,
    add,
    orders,
    score,
)
from ai.training.prose.overlap.pairs.prepare import CUT, EXCHANGE, SIX, TAGS, WRITERS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.pairs.compare import Scores


class Case(NamedTuple):
    """One complete answer after a cut, with common scoring conditions."""

    answer: Answer
    new: bool
    alpha: bool
    sparse: bool
    internal: Scores
    joined: Scores


type Sample = list[Case | None]


def labels(*, new: bool, alpha: bool, sparse: bool) -> list[str]:
    """Keep common subsets independent of scores or membership counts."""
    panels = ["all"]
    if sparse:
        panels.append("sparse")
    if new:
        panels.append("new")
        if alpha:
            panels.append("new_alpha")
        if sparse:
            panels.append("new_sparse")
    return panels


def evaluate(work: Path, name: str) -> Sample:
    """Compute scores and compare authors or emitted orders to the alternatives."""
    ranks: dict[str, Ranking] = defaultdict(Ranking)
    selected: Sample = []
    abstentions = short = 0
    for cut, tag, reply, pair in zip(
        read(CUT, work / "cuts"),
        read(TAGS, work / "tags"),
        read(SIX, work / name),
        read(FIELDS, work / (name + ".cells")),
        strict=True,
    ):
        if not complete(reply):
            selected.append(None)
            if reply[0] == UNAVAILABLE:
                abstentions += 1
            else:
                short += 1
            continue
        clear, known, _, seen = tag
        new = bool(clear and known and not seen)
        alpha = bool(tag[2])
        sparse = bool(cut[3])
        choices = orders(reply, pair[:15])
        if name == "author" and seen and choices[0][0] != 15:
            raise ValueError("An observed answer lacks a pair witness")
        challenge = [s for s in choices if s[1] == 5] if choices[0][1] == 5 else []
        matched = [s for s in challenge if s[2:4] == choices[0][2:4]]
        for panel in labels(new=new, alpha=alpha, sparse=sparse):
            ranks[panel].record(choices)
            if len(challenge) >= 2:
                ranks["adj_" + panel].record(challenge)
            if len(matched) >= 2:
                ranks["matched_" + panel].record(matched)
        selected.append(
            Case(reply, new, alpha, sparse, choices[0], score(pair[15:], ACROSS))
        )
    print(
        "writer", name, "sample", len(selected), "abstain", abstentions, "short", short
    )
    print(
        "panel n orders full other_orders_full alone excluded neutral",
        *NAMES,
    )
    for panel, rank in sorted(ranks.items()):
        rank.output(panel)
    return selected


def outputs(results: dict[str, Choice]) -> None:
    """Show counts for each comparison, always keeping ties visible."""
    print("panel n original_only both other_only", *NAMES)
    for panel, totals in sorted(results.items()):
        totals.output(panel)


def exchange(work: Path, name: str, selected: Sample) -> None:
    """Evaluate pairs under assignment and exchange, holding the last k fixed."""
    results: dict[str, Choice] = defaultdict(Choice)
    ledger = read(EXCHANGE, work / "exchanges")
    cells = read(FIELDS, work / (name + ".exchanges"))
    for (k, i, j, sparse), pair in zip(ledger, cells, strict=True):
        a, b = selected[i], selected[j]
        if a is None or b is None:
            continue
        own = add(a.joined, b.joined)
        other = add(score(pair[:15], ACROSS), score(pair[15:], ACROSS))
        if own[1] != other[1]:
            raise ValueError("An adjacent relation changed in the exchange")
        panels = labels(
            new=a.new and b.new, alpha=a.alpha and b.alpha, sparse=bool(sparse)
        )
        if own[5] == other[5] == 30:
            panels.append("nearby")
            if a.new and b.new:
                panels.append("nearby_new")
        if own[2:4] == other[2:4] and own[5] == other[5]:
            panels.append("matched")
            if a.new and b.new:
                panels.append("matched_new")
        for panel in panels:
            results[f"{k}_{panel}"].record(own, other, 30)
    print("exchange", name)
    outputs(results)


def compare(
    work: Path, name: str, reference: Sample, emitted: Sample, *, fallback: str = ""
) -> None:
    """Compare actual and emitted replies across the very same opening."""
    results: dict[str, Choice] = defaultdict(Choice)
    width = (
        numbers(work / "one.widths")[::7]
        if (fallback or name).startswith("one_")
        else numbers(work / "three.widths")
    )
    same = count = 0
    for a, b, w in zip(reference, emitted, width, strict=True):
        if a is None or b is None:
            continue
        count += 1
        if a.answer == b.answer:
            same += 1
        panels = labels(new=a.new, alpha=a.alpha, sparse=a.sparse)
        panels.append("wide" if w >= 5 else "short")
        if w < 5:
            if a.new:
                panels.append("short_new")
                if (
                    a.internal[0] == b.internal[0] == 15
                    and a.joined[1] == b.joined[1] == 1
                ):
                    panels.append("short_new_supported")
            if a.answer[0] == b.answer[0]:
                panels.append("short_same_first")
        for panel in panels:
            results[panel].record(a.joined, b.joined, 15)
    print("author_vs", name, "both_complete", count, "identical", same)
    outputs(results)


def report(root: Path, split: str, *, author_only: bool) -> None:
    """Run the fixed comparisons using only recorded cell sets."""
    work = root / "prose" / "overlap" / "pairs" / split
    reference = evaluate(work, "author")
    exchange(work, "author", reference)
    if not author_only:
        for writer in WRITERS:
            selected = evaluate(work, writer)
            exchange(work, writer, selected)
            compare(work, writer, reference, selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--author-only", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    report(base, args.split, author_only=args.author_only)
