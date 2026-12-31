"""Check whether exact extended continuations already occurred in the available books."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.open.report import several, whole, word
from ai.training.parallel.revision.errata.open.run import results
from ai.training.parallel.revision.errata.open.streams import ids

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.parallel.revision.errata.open.run import Result


def span(tokens: Sequence[str]) -> bytes:
    """Include token boundaries to prevent matching the end of a longer word."""
    return b" " + " ".join(tokens).encode() + b" "


def known(examples: list[Result], forms: set[bytes]) -> set[bytes]:
    """Group by two internal symbols to avoid scanning every book for every answer."""
    pieces: dict[bytes, set[bytes]] = defaultdict(set)
    for q in examples:
        pieces[span(q.suffix[1:3])].add(span(q.suffix))
    for form in forms:
        pieces[form].add(form)
    seen: set[bytes] = set()
    for book in ids("learn"):
        text = b" " + (DEST / "parts" / book).read_bytes().replace(b"\n", b" ")
        for signature, choices in pieces.items():
            if signature in text:
                seen.update(c for c in choices if c in text)
    return seen


def visible(q: Result) -> bytes:
    """Discard all later tokens, including the answer itself."""
    lines = (DEST / "parts" / q.name).read_bytes().splitlines()
    prefix = b" ".join(lines[q.row].split()[: q.stop])
    return b" " + b" ".join([*lines[: q.row], prefix]) + b" "


def check() -> None:
    """Look for prior occurrences of complete tails and each newly written word."""
    examples = [
        q for q in results("check") if q.scope and whole(q, "nearby") and several(q)
    ]
    fresh = [q for q in results("check") if q.scope and q.fresh and word(q, "joint")]
    forms = {span([q.target]) for q in fresh}
    preceding = known(examples, forms)
    repeats = copied = moved = from_book = 0
    for q in examples:
        prior = visible(q)
        whole_tail = span(q.suffix)
        repeats += whole_tail in preceding
        copied += whole_tail in prior
        if q.at >= 0:
            start, end = q.passage[:2]
            moved += 1
            from_book += span(q.suffix[start:end]) in prior
        if whole_tail in preceding or whole_tail in prior:
            print(q.name, q.row, q.stop, "already observed", q.suffix)
    print(len(examples), "whole endings", repeats, "in learning", copied, "in prefix")
    print(moved, "moved passages", from_book, "in prefix")
    if forms & preceding:
        raise ValueError("Previously observed word in learning books")
    for q in fresh:
        if span([q.target]) in visible(q):
            raise ValueError(f"Previously visible word in {q.name}")
        print(q.name, q.row, q.stop, "new word", q.x, q.target)


if __name__ == "__main__":
    check()
