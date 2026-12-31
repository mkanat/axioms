"""Replay every positive result against the prepared text before integer encoding."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.checks.exposure.missing import locations
from ai.training.recurrence.checks.exposure.prepare import OUT, ROOT
from ai.training.recurrence.checks.exposure.project import letters, plain
from ai.training.recurrence.checks.exposure.score import sites

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.checks.exposure.project import Words


class Example(NamedTuple):
    """Evidence to recheck at one training paragraph."""

    method: str
    start: int
    stop: int
    reply: Words


def examples(*, articles: bool) -> Iterator[tuple[int, Example]]:
    """Keep each reported positive, counting a shared development and test query twice."""
    pos = 2 if articles else 0
    for split in ("dev", "test"):
        with (OUT / f"{split}.exact").open(encoding="utf-8") as infile:
            for line in infile:
                z = line.split()
                row = int(z[pos])
                if row >= 0:
                    q = tuple(z[5:])
                    start = int(z[pos + 1])
                    yield row, Example(split, start, start + len(q), q)
    if articles:
        for q, evidence in sites().items():
            for key, t in zip(evidence._fields, evidence, strict=True):
                if t.row >= 0:
                    yield t.row, Example(key, t.start, t.stop, q)
        for part, place in locations():
            if place.row >= 0:
                yield place.row, Example("part", place.start, place.stop, part)


def matches(words: Words, check: Example) -> bool:
    """Check raw Masses or projected strings at the reported offsets."""
    method, start, stop, reply = check
    if not 0 <= start < stop or (method != "anywhere" and stop > len(words)):
        return False
    if method == "anywhere":
        full = "".join(plain(words)).encode()
        return full[start:stop] == "".join(plain(reply)).encode() and stop <= len(full)
    span = words[start:stop]
    if method in {"alpha", "part"}:
        return (
            span[0].isalpha() and span[-1].isalpha() and letters(span) == letters(reply)
        )
    if method in {"alnum", "whole"}:
        if len(plain((span[0], span[-1]))) != 2:
            return False
        a, b = plain(span), plain(reply)
        return (a == b) if method == "alnum" else "".join(a) == "".join(b)
    if method not in {"dev", "test"}:
        raise ValueError("Unknown projection")
    return span == reply


def run(*, articles: bool) -> None:
    """Stream unencoded rows once, decoding only paragraphs with witnesses."""
    checks: dict[int, list[Example]] = defaultdict(list)
    for row, item in examples(articles=articles):
        checks[row].append(item)
    counts: Counter[str] = Counter()
    corpus = "articles" if articles else "encyclopedia"
    at = 0
    with (ROOT / corpus / "train.txt").open("rb") as raw:
        for row in sorted(checks):
            words = tuple(next(islice(raw, row - at, None)).decode().casefold().split())
            at = row + 1
            for check in checks[row]:
                if not matches(words, check):
                    raise ValueError(
                        f"Incorrect {corpus} witness on row {row} for {check}"
                    )
                counts[check.method] += 1
    print(
        corpus,
        len(checks),
        "different rows",
        sum(counts.values()),
        "matches",
        flush=True,
    )
    for label, n in sorted(counts.items()):
        print(label, n, flush=True)


if __name__ == "__main__":
    run(articles=False)
    run(articles=True)
