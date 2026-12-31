"""Check the surviving placements by enumerating the original literal sites."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.live.rollout.width.witnesses.run import (
    direct,
    records,
)
from ai.training.prose.opening.interior.mutual.audit import Reader
from ai.training.prose.opening.interior.resolve.run import pad

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.live.rollout.width.run import (
        TrialRow,
    )
    from ai.training.prose.opening.ledger import Tokens


def replies(s: Reader, q: TrialRow) -> Iterator[tuple[Tokens, bool]]:
    """Use the terminal triple of W, including every site before extending it."""
    table = s.candidates
    i = s.position
    while table[i] < q.number:
        i += table[i + 1] + 2
    if table[i] != q.number:
        raise ValueError("Missing pool")
    s.position = i + 2 + table[i + 1]
    excluded = {s.pages[s.matrix.site(site).row] for site in table[i + 2 : s.position]}
    end = s.target.starts[q.row] + q.cut
    w = tuple(s.target.text[end - q.w : end])
    lo, hi = s.counts[w[-1] : w[-1] + 2]
    content = s.train.text

    def pair(p: int) -> tuple[int, int]:
        return content[p - 1], content[p - 2] if content[p - 1] else 0

    key = w[-2], w[-3]
    begin = bisect_left(s.positions, key, lo, hi, key=pair)
    stop = bisect_right(s.positions, key, begin, hi, key=pair)
    for at in s.positions[begin:stop]:
        if tuple(content[at - q.w + 1 : at + 1]) == w:
            page = s.pages[bisect_right(s.train.starts, at) - 1]
            yield pad(tuple(content[at + 1 : at + 7])), page not in excluded


def verify(split: str) -> None:
    """Compare independent counts at regular intervals and the first cases in each group."""
    reader = Reader(split)
    checked: Counter[tuple[int, str]] = Counter()
    n = total = 0
    for i, (q, pair, prefix) in enumerate(records(split)):
        key = (
            q.pair.evidence,
            "outside" if pair.different else "inside" if pair.keep else "none",
        )
        if i % 503 and checked[key] >= 12:
            continue
        checked[key] += 1
        sites = list(replies(reader, q))
        total += len(sites)
        n += 1
        if (
            direct(q.pair.words, q.pair.k, q.pair.outside, sites) != pair
            or direct(q.prefix.words, q.prefix.k, q.prefix.outside, sites) != prefix
        ):
            raise ValueError("Different sites")
    print(split, n, "openings", total, "original sites")
    for key in sorted(checked):
        print(*key, checked[key])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    verify(parser.parse_args().split)
