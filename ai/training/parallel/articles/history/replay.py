"""Recompute agreements in order, before reading each target paragraph."""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.corpus.articles.prepare import DEST
from ai.training.parallel.articles.history.donor import donors
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.history.select import ballots
from ai.training.parallel.articles.origins import HISTORY, MAX_PREFIX, SUFFIX, prompts

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.history.run import Panel
    from ai.training.parallel.articles.origins import Prompt, Rank


def rank(old: Row, start: Row, n: int) -> Rank:
    """Count aligned positions from scratch without storing pairs."""
    match = [0] * (len(start) - SUFFIX + 1)
    for x in old[:-SUFFIX]:
        previous = match
        match = [0]
        for j, y in enumerate(start[:-SUFFIX]):
            match.append(max(previous[j + 1], match[j], previous[j] + (x == y)))
    length = match[-1] + SUFFIX
    signed = sum(old[-i] == start[-i] for i in range(1, min(len(old), len(start)) + 1))
    return Fraction(length, max(len(old), len(start))), length, signed, n, -len(old)


def check(q: Prompt, p: Panel, earlier: dict[int, Row]) -> None:
    """Check donor order and aggregate the actual voter sets explicitly."""
    if earlier[q.previous] != q.old + q.tail or q.key() != (p.row, p.cut):
        raise ValueError("Changed request")
    maxima = []
    for n, row in earlier.items():
        ranks = [
            rank(row[:u], q.start, n)
            for u in range(4, min(MAX_PREFIX, len(row)) + 1)
            if row[u - SUFFIX : u] == q.start[-SUFFIX:]
        ]
        if ranks:
            maxima.append(max(ranks))
    options = donors(q, earlier)
    if sorted(maxima, reverse=True) != [o.rank for o in options] or p.sources != tuple(
        o.prompt.previous for o in options
    ):
        raise ValueError("Donor rank or completeness mismatch")
    voters = ballots(options)
    eligible = {
        t
        for ballot in voters
        if ballot.source.suffix == max(c.suffix for c in options)
        for t in ballot.choices
    }
    if eligible != set(p.eligible):
        raise ValueError("Changed alternatives")
    top = None
    result = None
    for t in eligible:
        sources = [v for v in voters if t in v.choices]
        owner = max(sources, key=lambda v: (v.source.suffix, v.source.rank))
        support = len(sources)
        variety = len({v.source.copy for v in sources})
        total = (support, variety, owner.source.rank, -owner.choices.index(t))
        if top is None or total > top:
            result = (t, owner.source.prompt.previous, support, variety)
            top = total
    if result != (p.answers["agreement"], p.source, p.support, p.distinct):
        raise ValueError("Changed outcome")


def replay(split: str) -> None:
    """Read a row's text only after all its openings have been checked."""
    pending = zip(prompts(split), panels(split), strict=True)
    item = next(pending, None)
    recent: deque[tuple[int, Row]] = deque(maxlen=HISTORY)
    page = ""
    total = 0
    with (
        (DEST / f"{split}.ids").open(encoding="utf-8") as ids,
        (DEST / f"{split}.txt").open(encoding="utf-8") as text,
    ):
        for i, line in enumerate(ids):
            if line != page:
                recent.clear()
                page = line
            starts = []
            while item is not None and item[0].row == i:
                q, p = item
                if q.page != page.strip():
                    raise ValueError("Page mismatch")
                check(q, p, dict(recent))
                starts.append(q.start)
                total += 1
                item = next(pending, None)
            row = tuple(next(text).split())
            if any(row[: len(start)] != start for start in starts):
                raise ValueError("Prefix mismatch")
            recent.append((i, row))
        if text.read(1) or item is not None:
            raise ValueError("Excess text or predictions")
    print(split, total, "replayed from earlier paragraphs")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", default="dev", choices=["dev", "test"])
    replay(cli.parse_args().split)
