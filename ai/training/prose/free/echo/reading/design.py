"""Select repeaters, additional changed articles and author calibrations."""

from __future__ import annotations

from heapq import nsmallest
from itertools import starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.metrics import prefix, repeated
from ai.training.prose.free.reading.design import (
    Form,
    Panel,
    Trial,
    key,
    replies,
)
from ai.training.prose.free.reading.material import SHORT, Corpus
from ai.training.prose.free.sample import GROUPS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.reading.material import Answer, Words
    from ai.training.prose.free.sample import Opening

ORIGINAL = "combined6"
CHANGES = ("signed", "never", "literal", "observed")
SAMPLES = ("repeat", "other", "author")
TARGET = 192


class Pair(NamedTuple):
    """Two zero-based starts, with both copies wholly in the new text."""

    first: int
    second: int

    def kept(self, before: Words, after: Words) -> bool:
        """Require the original six at both of its original positions."""
        span = before[self.first : self.first + SHORT]
        return all(after[i : i + SHORT] == span for i in self)


def first_pair(words: Words) -> Pair | None:
    """Take the first completed repetition, allowing overlapping spans."""
    seen: dict[Words, int] = {}
    for i in range(len(words) - SHORT + 1):
        span = words[i : i + SHORT]
        if span in seen:
            return Pair(seen[span], i)
        seen[span] = i
    return None


def shift(before: Answer, after: Answer) -> int:
    """Move the cut past all complete steps before the changed proposal."""
    if before == after or before.at(SHORT) != after.at(SHORT):
        raise ValueError("Expected different replies sharing the first step")
    n = prefix(before.words, after.words)
    return n - n % SHORT


def ledgers(
    original: Path, changed: Path
) -> Iterator[tuple[Opening, dict[str, Answer]]]:
    """Check both issue manifests and the alignment of every reply."""
    prior = replies(original, (ORIGINAL,))
    trials = replies(changed, (ORIGINAL, *CHANGES))
    for (q, issued), (request, answers) in zip(prior, trials, strict=True):
        before = issued[ORIGINAL]
        if q != request or before != answers[ORIGINAL]:
            raise ValueError(("Changed opening or original reply", q))
        for name in CHANGES:
            answer = answers[name]
            if answer.at(SHORT) != before.at(SHORT):
                raise ValueError(("Changed first step", q, name))
            if name != "observed" and answer != before and not repeated(before.words):
                raise ValueError(("Change outside repeat pool", q, name))
        yield q, answers


def select(
    group: str,
    entries: Iterator[tuple[Opening, dict[str, Answer]]],
    corpus: Corpus,
    target: int = TARGET,
) -> list[Panel]:
    """Draw only by writer answers, then add the remaining author repeats."""
    repeats = []
    changes = []
    authors = {}
    available = 0
    for q, answers in entries:
        available += 1
        before = answers[ORIGINAL]
        if repeated(before.words):
            repeats.append((q, answers))
        else:
            if before != answers["observed"]:
                changes.append((q, {ORIGINAL: before, "observed": answers["observed"]}))
            author = corpus.author(q)
            if repeated(author.words):
                authors[q] = {"author": author}

    def trial(q: Opening, answers: dict[str, Answer]) -> Trial:
        given = corpus.opening(q)
        forms = {name: Form(given, a) for name, a in answers.items()}
        forms["author"] = Form(given, corpus.author(q))
        return Trial(q, forms, corpus.clean(q))

    other = nsmallest(target, changes, key=lambda t: key("echo.other.1", group, t[0].n))
    for q, _ in other:
        authors.pop(q, None)
    return [
        Panel(
            f"{group}.{name}",
            available,
            available,
            count,
            list(starmap(trial, items)),
        )
        for name, count, items in (
            ("repeat", len(repeats), repeats),
            ("other", len(changes), other),
            ("author", len(authors), list(authors.items())),
        )
    ]


def design(base: Path, split: str, *, pilot: bool) -> list[Panel]:
    """Use the parent's original, disjoint, one-request-per-article draws."""
    root = base / "prose" / "free"
    corpus = Corpus(base, split)
    panels = []
    seen: set[int] = set()
    for group in GROUPS:
        rows = ledgers(root / split / group, root / "echo" / split / group)
        for p in select(group, rows, corpus):
            for trial in p.cases:
                if not pilot and trial.q.page in seen:
                    raise ValueError("Repeated article across samples")
                seen.add(trial.q.page)
            panels.append(p)
    return panels
