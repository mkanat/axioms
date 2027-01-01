"""Count new combinations at every separation before assigning readers."""

from __future__ import annotations

import csv
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import median
from typing import TYPE_CHECKING, NamedTuple

from ai.training.mobility.pg19 import PG, TRAIN
from ai.training.mobility.transfer.compose.books.generate import (
    Row,
    eligible,
    fingerprint,
    mapping,
)
from ai.training.mobility.transfer.compose.run import learn, rows
from ai.training.mobility.transfer.single.encode import digest

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HERE = Path(__file__).parent


def titles() -> list[str]:
    """Use a separate stretch of the same shared post-prefix order."""
    n = 0
    after = []
    with (PG / "books.tsv").open(encoding="utf-8") as src:
        for item in csv.DictReader(src, delimiter="\t"):
            if item["split"] == "train":
                if n >= 200_000_000:
                    after.append(item["id"])
                n += int(item["tokens"])
    return sorted(after, key=lambda doc: digest("next-book/" + doc))[11000:13000]


def prefix() -> Iterator[list[str]]:
    """Keep the paragraph crossing 100 million as in the scale experiment."""
    n = 0
    with TRAIN.open(encoding="utf-8") as source:
        while n < 100_000_000:
            tokens = next(source).split()
            n += len(tokens)
            yield tokens


def brown() -> dict[str, str]:
    """Restore the original Brown score and support cutoffs."""
    return {w: v for w, (v, s) in learn(rows("train")).items() if s >= 0.05}


class Source(NamedTuple):
    """Map plus all cooccurrences among its targets."""

    name: str
    fixed: dict[str, str]
    seen: dict[str, set[str]]


def index(
    name: str, fixed: dict[str, str], training: Iterable[list[str]], texts: set[bytes]
) -> Source:
    """Keep pairs witnessed at distinct positions in one unit."""
    seen: dict[str, set[str]] = {w: set() for w in fixed.values()}
    n = 0
    for row in training:
        n += len(row)
        if eligible(row):
            texts.add(fingerprint(row))
        targets = [w for w in row if w in seen]
        distinct = set(targets)
        for w in distinct:
            if w in seen[w] or targets.count(w) > 1:
                seen[w].update(distinct)
            else:
                seen[w].update(distinct)
                seen[w].discard(w)
    possible = len(seen) * (len(seen) - 1) // 2
    observed = sum(len(v - {u}) for u, v in seen.items()) // 2
    print(
        name,
        "tokens",
        n,
        "map",
        len(fixed),
        "targets",
        len(seen),
        "unobserved pairs of distinct targets",
        possible - observed,
        "of",
        possible,
        flush=True,
    )
    return Source(name, fixed, seen)


class Hit(NamedTuple):
    """One unique paragraph candidate and its two coverage metrics."""

    key: bytes
    best: Row
    span: int
    different: Row | None
    different_span: int


def find(
    source: Source, doc: str, line: int, tokens: list[str], key: bytes
) -> Hit | None:
    """Keep the best placement and minimum span of any valid placement separately."""
    pos = [i for i, w in enumerate(tokens) if w in source.fixed]
    best = None
    span = len(tokens)
    different = None
    different_span = len(tokens)
    for i, j, k in combinations(pos, 3):
        x, y, z = tokens[i], tokens[j], tokens[k]
        if len({x, y, z}) != 3:
            continue
        a, b, c = source.fixed[x], source.fixed[y], source.fixed[z]
        if b in source.seen[a] or c in source.seen[a] or c in source.seen[b]:
            continue
        row = Row(doc, line, i, j, k, 7)
        span = min(span, k - i)
        if len({a, b, c}) == 3:
            different_span = min(different_span, k - i)
            if different is None or row.rank() < different.rank():
                different = row
        if best is None or row.rank() < best.rank():
            best = row
    if best is None:
        return None
    return Hit(key, best, span, different, different_span)


def inventory(sources: list[Source], training: set[bytes]) -> dict[str, list[Hit]]:
    """Scan the full held slice and remove all exact repeats, including the first."""
    counts: Counter[bytes] = Counter()
    found: dict[str, list[Hit]] = {s.name: [] for s in sources}
    total = 0
    for doc in titles():
        with (PG / "parts" / doc).open(encoding="utf-8") as src:
            for line, text in enumerate(src):
                total += 1
                tokens = text.split()
                if not eligible(tokens):
                    continue
                key = fingerprint(tokens)
                counts[key] += 1
                if key in training:
                    continue
                for source in sources:
                    hit = find(source, doc, line, tokens, key)
                    if hit:
                        found[source.name].append(hit)
    print(
        "Paragraphs",
        total,
        "complete",
        counts.total(),
        "fresh unique",
        sum(n == 1 and k not in training for k, n in counts.items()),
        flush=True,
    )
    return {
        name: [h for h in items if counts[h.key] == 1] for name, items in found.items()
    }


def summarize(
    name: str, hits: list[Hit], *, adjacent: bool, different: bool
) -> list[Row]:
    """Measure span and coverage per paragraph and book."""
    spans = []
    books: dict[str, int] = {}
    choices: dict[str, Row] = {}
    for hit in hits:
        row = hit.different if different else hit.best
        if row is None:
            continue
        gap, width, _ = row.rank()
        if adjacent and gap != 1:
            continue
        span = width if adjacent else hit.different_span if different else hit.span
        spans.append(span)
        books[row.doc] = min(books.get(row.doc, span), span)
        if row.doc not in choices or row.rank() < choices[row.doc].rank():
            choices[row.doc] = row
    print(
        name,
        "adjacent" if adjacent else "any",
        "distinct targets" if different else "all targets",
    )
    for label, values in (("paragraphs", spans), ("titles", list(books.values()))):
        if values:
            print(
                label,
                len(values),
                "min median max",
                min(values),
                median(values),
                max(values),
                sorted(Counter(values).items()),
            )
        else:
            print(label, 0)
    return list(choices.values())


def main() -> None:
    """Freeze the designated census and the separate four-title check."""
    texts: set[bytes] = set()
    sources = [
        index("brown", brown(), rows("train"), texts),
        index("books", mapping(), prefix(), texts),
    ]
    for name, hits in inventory(sources, texts).items():
        if name == "brown":
            summarize(name, hits, adjacent=False, different=False)
            summarize(name, hits, adjacent=True, different=False)
        general = summarize(name, hits, adjacent=False, different=True)
        close = summarize(name, hits, adjacent=True, different=True)
        sample = close if len(close) >= 400 else general
        with (HERE / f"{name}.tsv").open("w", encoding="utf-8") as out:
            for r in sample[:600]:
                print(*r, sep="\t", file=out)


if __name__ == "__main__":
    main()
