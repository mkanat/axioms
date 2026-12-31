"""Look for the supplied prompt and its completion in any training paragraph."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.score import cases

if TYPE_CHECKING:
    from pathlib import Path

type Query = tuple[str, ...]


def matches(directory: Path, queries: set[Query]) -> set[Query]:
    """Check exact case-folded, contiguous token sequences within a single row."""
    source = Index(directory)
    return {q for q in queries if source.contains(source.encode(q))}


def overlap(queries: set[Query]) -> set[Query]:
    """Check all the parts, closing each large index before opening the next."""
    found = set[Query]()
    for s in shards():
        found.update(matches(s.directory, queries - found))
        print(s.name, len(found), "of", len(queries), flush=True)
    return found


def report() -> None:
    """Test both input and output even when the continuation is incorrect."""
    query = Counter[tuple[str, Query]]()
    for i, x in enumerate(cases("title", 1)):
        kind = "direct" if i % 4 < 2 else "other"
        prefix = tuple(tokenize(x.request.prompt).casefold().split())
        query[(kind, prefix)] += 1
        proposal = x.word("both")
        if proposal:
            prompt = (*prefix, *proposal.split())
            query[(kind + "/generated", prompt)] += 1
            if x.correct():
                query[(kind + "/right", prompt)] += 1
    found = overlap({q for _, q in query})
    totals: Counter[str] = Counter()
    seen: Counter[str] = Counter()
    for (group, q), n in query.items():
        totals[group] += n
        if q in found:
            seen[group] += n
    for name, count in sorted(totals.items()):
        print(name, seen[name], "of", count)


if __name__ == "__main__":
    report()
