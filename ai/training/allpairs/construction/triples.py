"""Observe responses to two simultaneous substitutions in the same pair of rows."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.allpairs.construction.panel import DEST
from ai.training.completion.index import Index
from ai.training.utterances.changes import load
from ai.training.utterances.observe import DATA, MAX_ROWS, MAX_WORDS, simple

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.observe import Example, Words

type Triple = tuple[int, int, int, int, int, int]
type Context = tuple[int, int, int, int, int]
type Marginal = dict[tuple[int, int, int], int]


def aligned(
    rows: list[Example], i: int, j: int, k: int
) -> Iterator[tuple[Words, Words]]:
    """Supply row pairs agreeing outside three offsets with two actual changes."""
    groups: dict[Words, int | list[int]] = {}
    for p, (_, row) in enumerate(rows):
        key = row[:i] + row[i + 1 : j] + row[j + 1 : k] + row[k + 1 :]
        previous = groups.get(key)
        if previous is None:
            groups[key] = p
        elif isinstance(previous, int):
            groups[key] = [previous, p]
        elif len(previous) <= MAX_ROWS:
            previous.append(p)
    for group in groups.values():
        if isinstance(group, list) and len(group) <= MAX_ROWS:
            for a, b in combinations(group, 2):
                x, y = rows[a][1], rows[b][1]
                if x[i] != y[i] and x[j] != y[j]:
                    yield x, y


def build() -> None:
    """Only the initial directly reachable pairs can trigger a joint lookup."""
    index = Index(DATA / "index")
    eligible = {
        (x, y, u, v.word) for (x, y, u, _), v in load("after").items() if u != v.word
    }
    counts: Counter[Triple] = Counter()
    for size in range(4, MAX_WORDS + 1):
        rows = simple(index, size)
        for i, j, k in combinations(range(size), 3):
            for a, b in aligned(rows, i, j, k):
                if (a[i], b[i], a[j], b[j]) in eligible:
                    counts[(a[i], b[i], a[j], b[j], a[k], b[k])] += 1
                if (b[i], a[i], b[j], a[j]) in eligible:
                    counts[(b[i], a[i], b[j], a[j], b[k], a[k])] += 1
        print(size, len(counts), counts.total(), flush=True)
    DEST.mkdir(parents=True, exist_ok=True)
    with (DEST / "triples.tsv").open("w", encoding="utf-8") as stream:
        for key, n in sorted(counts.items()):
            print(*key, n, sep="\t", file=stream)


def decisions() -> tuple[dict[Context, int], Marginal, Marginal]:
    """Require the same repeated strict majority as with two holes."""
    pooled: dict[tuple[int, int, int], Counter[int]] = {}
    totals: Counter[Context] = Counter()
    candidates: dict[Context, tuple[int, int]] = {}
    with (DEST / "triples.tsv").open(encoding="utf-8") as stream:
        for row in stream:
            x, y, u, v, w, z, n = map(int, row.split())
            key = (x, y, u, v, w)
            totals[key] += n
            pooled.setdefault((x, y, w), Counter())[z] += n
            if n >= 2 and n > candidates.get(key, (0, 0))[0]:
                candidates[key] = (n, z)
    joint = {key: z for key, (n, z) in candidates.items() if 2 * n > totals[key]}
    majority: Marginal = {}
    changed: Marginal = {}
    for key, counts in pooled.items():
        best = max(counts, key=lambda z: (counts[z], -z))
        if counts[best] >= 2 and 2 * counts[best] > counts.total():
            majority[key] = best
        counts.pop(key[2], None)
        if counts:
            changed[key] = max(counts, key=lambda z: (counts[z], -z))
    return joint, majority, changed


if __name__ == "__main__":
    build()
