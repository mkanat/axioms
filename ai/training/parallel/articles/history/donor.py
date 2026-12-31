"""Find one alignment for each earlier paragraph with the same last three Masses."""

from __future__ import annotations

from fractions import Fraction
from itertools import groupby, takewhile
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.align import intervals, replace
from ai.training.parallel.articles.origins import (
    HISTORY,
    MAX_PREFIX,
    SUFFIX,
    Prompt,
    aligned,
    prompts,
)
from ai.training.parallel.articles.propose import horizon

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Positions, Row
    from ai.training.parallel.articles.origins import Rank


class Candidate(NamedTuple):
    """Keep the visible alignment and its two proposed continuations together."""

    prompt: Prompt
    positions: Positions
    rank: Rank
    suffix: int
    copy: Row
    reuse: Row


def contexts(split: str) -> Iterator[tuple[Prompt, dict[int, Row]]]:
    """Restrict each prompt to its own prefix and its 16 earlier paragraphs."""
    articles = Articles(split)
    for page, group in groupby(prompts(split), key=lambda q: q.page):
        p = articles.by_id(page)
        rows = articles.paragraphs(p)
        for q in group:
            if not p.first <= q.row < p.stop:
                raise ValueError("Wrong article")
            earlier = {
                i: tuple(rows[i - p.first].split())
                for i in range(max(p.first, q.row - HISTORY), q.row)
            }
            if earlier[q.previous] != q.old + q.tail:
                raise ValueError("Missing or mismatched source paragraph")
            yield q, earlier


def candidate(q: Prompt) -> Candidate:
    """Score an opening without requiring its ending to repeat a symbol."""
    positions = aligned(q.old, q.start)
    size = max(len(q.old), len(q.start))
    same = tuple(
        x == y for x, y in zip(reversed(q.old), reversed(q.start), strict=False)
    )
    suffix = sum(takewhile(bool, same))
    rank = (
        Fraction(len(positions), size),
        len(positions),
        sum(same),
        q.previous,
        -len(q.old),
    )
    changes = set(intervals(q.old, q.start, positions))
    return Candidate(
        q, positions, rank, suffix, horizon(q.tail), horizon(replace(q.tail, changes))
    )


def donors(q: Prompt, earlier: dict[int, Row]) -> tuple[Candidate, ...]:
    """Order by best alignment, giving each prior paragraph one proposed tail."""
    proposals = []
    for p, row in earlier.items():
        if not q.row - HISTORY <= p < q.row:
            raise ValueError("Paragraph outside the history")
        options = (
            candidate(Prompt(q.page, q.row, q.start, p, row[:u], row[u:]))
            for u in range(4, min(MAX_PREFIX, len(row)) + 1)
            if row[u - SUFFIX : u] == q.start[-SUFFIX:]
        )
        entry = max(options, key=lambda c: c.rank, default=None)
        if entry is not None:
            proposals.append(entry)
    return tuple(sorted(proposals, key=lambda c: c.rank, reverse=True))
