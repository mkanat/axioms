"""Verify and compare each switched reply against its assigned fallback."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.overlap.audit import UNAVAILABLE, numbers
from ai.training.prose.overlap.pairs.audit import (
    answers,
    exchanges,
    matrix,
    occurrences,
    replay,
)
from ai.training.prose.overlap.pairs.compare import Choice
from ai.training.prose.overlap.pairs.report import compare, evaluate, exchange, outputs

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.pairs.report import Sample
    from ai.training.prose.overlap.replies.exposure import Ledger


def audit(root: Path, sources: list[Ledger], work: Path, *, pilot: bool) -> None:
    """Check witnesses and orientations of every retrieved signed offset."""
    train = root / "links" / "index" / "text"
    witnesses = work / "witnesses"
    if pilot:
        replay(train, witnesses)
    occurrences(train, witnesses)
    table = matrix(witnesses)
    for source in sources:
        print("audit", source.name, source.fallback)
        for name in ("author", "emitted", source.fallback):
            answers(work / source.name, table, name, literal=True)
            exchanges(work / source.name, table, name)


def prefix(reference: Answer, words: Answer) -> int:
    """Count matching positions through the first disagreement."""
    for i, (a, b) in enumerate(zip(reference, words, strict=True)):
        if a != b:
            return i
    return len(reference)


def paired(work: Path, originals: Sample, replies: Sample, fallback: Sample) -> None:
    """Contrast complete distinct replies against their actual alternatives."""
    sites = numbers(work / "emitted.six")
    results: dict[str, Choice] = defaultdict(Choice)
    same = shorter = 0
    for author, a, b, seen in zip(originals, replies, fallback, sites, strict=True):
        if (a is None) != (seen == UNAVAILABLE):
            raise ValueError("Different answer lengths in the two checks")
        if a and seen and a.internal[0] != 15:
            raise ValueError("Missing pair within observed answer")
        if a is None or b is None:
            shorter += 1
            continue
        if a.answer == b.answer:
            same += 1
            continue
        panels = ["distinct"]
        if not seen:
            panels.append("absent_reply")
        if author:
            if author.new:
                panels.append("new")
            first = prefix(author.answer, a.answer)
            second = prefix(author.answer, b.answer)
            if first == second:
                panels.append("equal_prefix")
            else:
                panels.append("reply_longer" if first > second else "fallback_longer")
        for panel in panels:
            results[panel].record(a.joined, b.joined, 15)
    print("reply_vs_fallback both_same", same, "incomplete", shorter)
    outputs(results)


def report(sources: list[Ledger], work: Path) -> None:
    """Report separate comparisons for each ledger of changed openings."""
    for source in sources:
        print("ledger", source.name, source.fallback)
        path = work / source.name
        reference = evaluate(path, "author")
        exchange(path, "author", reference)
        emitted = evaluate(path, "emitted")
        exchange(path, "emitted", emitted)
        compare(path, "emitted", reference, emitted, fallback=source.fallback)
        fallback = evaluate(path, source.fallback)
        exchange(path, source.fallback, fallback)
        compare(path, source.fallback, reference, fallback)
        paired(path, reference, emitted, fallback)
