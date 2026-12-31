"""Remove ambiguous sequences of notices and test other spellings."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.parallel.align import anchors
from ai.training.parallel.revision.errata.collect import read
from ai.training.parallel.revision.errata.frequency import counts
from ai.training.parallel.revision.errata.run import (
    Evidence,
    Trial,
    compare,
    score,
    unique,
)

if TYPE_CHECKING:
    from ai.training.parallel.revision.errata.collect import Mention


def almost(x: str, y: str) -> bool:
    """Allow all but one letter in order in the longer form."""
    return len(anchors(tuple(x), tuple(y))) >= max(len(x), len(y)) - 1


def single(rows: list[Mention]) -> list[Trial]:
    """Keep paragraphs with just one eligible pair."""
    multiplicity = Counter((q.book, q.row) for q in rows)
    earlier = Evidence(read("learn"))
    freq = counts({w for q in rows for w in (q.x, q.y)})
    results = []
    for q in rows:
        if multiplicity[(q.book, q.row)] != 1 or q.seen not in {1, 2}:
            continue
        a, b = freq[q.x], freq[q.y]
        guesses = {**earlier.predict(q.bridge), "frequent": compare(a, b)}
        results.append(
            Trial(
                q, guesses, min(a, b), max(a, b), frozenset((q.x, q.y)) in earlier.seen
            )
        )
    return unique(results)


def evaluate() -> None:
    """Contrast the initial screen with more selective ones."""
    few = single(list(read("check")))
    alpha = [q for q in few if all(s.isalpha() for s in q.given.bridge)]
    close = [q for q in alpha if almost(q.given.x, q.given.y)]
    score("Only pair", few)
    score("Letters", alpha)
    score("Near", close)
    score("Further", [q for q in alpha if not almost(q.given.x, q.given.y)])
    for text in (("amended", "from"), ("changed", "from"), ("changed", "to")):
        score(" ".join(text), [q for q in alpha if q.given.bridge == text])


if __name__ == "__main__":
    evaluate()
