"""Count distinct new exact matches and inspect their longest familiar pieces."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import UNAVAILABLE, Records, numbers
from ai.training.prose.overlap.pairs.audit import complete, read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.exposure import replies
from ai.training.prose.overlap.replies.groups import GROUPS, directory, ledgers
from ai.training.prose.overlap.replies.stream import FIELDS, width

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.exposure import Ledger


class Openings:
    """Keep row and article boundaries available for independent direct checks."""

    def __init__(self, data: Records) -> None:
        """Read only the supplied split and the vocabulary size."""
        self.data = data
        self.starts = [p - i - 2 for i, p in enumerate(data.starts)]
        base = data.root / "prose" / data.split
        self.pages = numbers(base / "pages")
        self.letters = (base / "letters").read_bytes()
        self.unknown = (data.train / "counts").stat().st_size // 4 - 1

    def previously_seen(self, row: int, start: int, words: Answer) -> bool:
        """Visit every possible earlier start up to the last wholly supplied six."""
        lo = self.data.starts[bisect_left(self.pages, self.pages[row])]
        text = self.data.text
        return any(
            text[i] == words[0] and tuple(text[i : i + 6]) == words
            for i in range(lo, start - 5)
        )


class Matches:
    """Count exact author recoveries, distinct answers, articles and overlaps."""

    def __init__(self, openings: Openings) -> None:
        """Reset all counts for each independent ledger."""
        self.openings = openings
        self.cases: Counter[Answer] = Counter()
        self.articles: set[int] = set()
        self.pairs: set[tuple[int, Answer]] = set()
        self.alphabetic = self.clear = self.disjoint = self.next = 0
        self.widths = [[0] * 4 for _ in range(6)]

    def record(self, rid: int, words: Answer, k: int) -> None:
        """Require exact order and recheck whether the answer was supplied."""
        group = self.widths[k]
        group[0] += 1
        data = self.openings.data
        author = data.six[rid]
        if author == UNAVAILABLE:
            return
        group[1] += 1
        if author:
            return
        group[2] += 1
        row = bisect_right(self.openings.starts, rid) - 1
        start = rid + row + 3
        if tuple(data.text[start : start + 6]) != words:
            return
        group[3] += 1
        if self.openings.previously_seen(row, start, words):
            raise ValueError("Exact match was supplied")
        page = self.openings.pages[row]
        self.articles.add(page)
        self.cases[words] += 1
        self.pairs.add((page, words))
        self.alphabetic += all(self.openings.letters[x] for x in words)
        self.clear += not any(data.rows[2 * row : 2 * row + 2])
        if start >= self.next:
            self.disjoint += 1
            self.next = start + 6

    def show(self, name: str) -> None:
        """Give distinct texts, article counts and opportunities by width."""
        used = Counter(words for _, words in self.pairs)
        print(
            name,
            self.cases.total(),
            len(self.cases),
            len(self.articles),
            len(self.pairs),
            self.disjoint,
            self.alphabetic,
            self.clear,
            sum(n == 1 for n in self.cases.values()),
            max(used.values(), default=0),
        )
        for k, row in enumerate(self.widths):
            if row[0]:
                print("width", k, *row)


def unsupplied(
    source: Ledger, work: Path, sites: Iterator[int]
) -> Iterator[tuple[int, Answer]]:
    """Rebuild the set of complete proposals with neither source available."""
    prior = iter(numbers(work / source.name / "earlier"))
    for rid, words in replies(source.path):
        if complete(words) and not next(sites) and not next(prior):
            yield rid, words
    if next(prior, None) is not None:
        raise ValueError("Unused local evidence")


def report(data: Records, batch: str) -> None:
    """Check alignment against the ordered records and print separate summaries."""
    base = data.root / "prose"
    sources = ledgers(base, data.split, batch)
    work = directory(base, data.split, sources)
    openings = Openings(data)
    hits = zip(read(SIX, work / "questions"), read(FIELDS, work / "hits"), strict=True)
    sites = iter(numbers(work / "positions"))
    print(
        "ledger exact distinct_text articles pairs disjoint alphabetic clear once max_articles"
    )
    print("width k proposals both_complete author_absent exact")
    for source in sources:
        stats = Matches(openings)
        for rid, words in unsupplied(source, work, sites):
            query, positions = next(hits)
            if query != words:
                raise ValueError("Piece records not aligned")
            stats.record(rid, words, width(query, positions, openings.unknown))
        stats.show(source.name)
    if next(sites, None) is not None or next(hits, None) is not None:
        raise ValueError("Unused evidence")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("batch", choices=GROUPS)
    args = parser.parse_args()
    report(Records(ROOT, args.split), args.batch)
