"""Probe absolute positions near paragraph edges and the signed integer limit."""

from __future__ import annotations

from bisect import bisect_left
from typing import TYPE_CHECKING

from ai.training.corpus.links.fetch import DEST
from ai.training.corpus.links.index.build import open_index
from ai.training.corpus.links.lookup import Paragraphs

if TYPE_CHECKING:
    from ai.training.completion.index import Index

LIMIT = 1 << 31


def check(t: Index, prose: Paragraphs) -> None:
    """Compare a spread of whole rows, short position lists and longer queries."""
    if len(prose) != len(t.starts) - 1 or len(prose) < 2 or len(t.text) <= LIMIT:
        raise ValueError("Expected the complete training split")
    boundary = t.row(LIMIT)
    last = len(prose) - 1
    rows = {0, 1, last - 1, last, boundary - 1, boundary, boundary + 1}
    rows.update(range(0, last, max(1, last // 250)))

    def key(pos: int) -> tuple[int, int, int]:
        left = t.text[pos - 1]
        return left, t.text[pos - 2] if left else 0, pos

    checked = longer = 0
    for r in sorted(rows):
        a, b = t.starts[r : r + 2]
        if (
            t.text[a - 1]
            or t.text[b - 1]
            or [t.words[w] for w in t.text[a : b - 1]]
            != prose.text(r).casefold().split()
        ):
            raise ValueError(f"Wrong paragraph at row {r}")
        sites = {a, a + 1, a + 2, b - 2}
        if r == boundary:
            sites.update(range(LIMIT - 2, LIMIT + 3))
        for p in sorted(sites):
            if not a <= p < b - 1:
                continue
            block = t.text[max(a, p - 2) : p + 1]
            witnesses = t.witnesses(block, len(block))
            i = bisect_left(witnesses, key(p), key=key)
            if i == len(witnesses) or witnesses[i] != p or t.row(p) != r:
                raise ValueError(f"Missing occurrence at {p}")
            if p - a >= 3:
                if not t.contains(t.text[max(a, p - 7) : p + 1]):
                    raise ValueError(f"Missing longer Collection ending at {p}")
                longer += 1
            checked += 1
    print(len(rows), "rows", checked, "edges", longer, "longer Collections")
    print("Row crossing the signed limit", boundary, *t.starts[boundary : boundary + 2])


if __name__ == "__main__":
    with Paragraphs("train") as source:
        check(open_index(DEST / "index"), source)
