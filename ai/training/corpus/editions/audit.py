"""Audit differences of division across source files and exposure across partitions."""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import (
    DEST,
    EDITIONS,
    SPLITS,
    Ref,
    partition,
    rows,
)
from ai.training.corpus.editions.overlap import (
    MINIMUM,
    letters,
    overlaps,
    projected,
    windows,
)
from ai.training.corpus.editions.usfm import verses

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.corpus.editions.overlap import Match

PRIORITY = ("missing", "empty", "adjacent", "heading", "caption", "ellipsis", "shift")
type Positions = dict[str, list[int]]


def excluded() -> set[Ref]:
    """Account for each original number exactly once, in the correct partition."""
    rejected = set()
    for split in SPLITS:
        kept = {item.ref for item in rows(split)}
        why: Counter[str] = Counter()
        with (DEST / f"{split}.excluded.tsv").open(encoding="utf-8") as f:
            for line in f:
                book, c, v, *flags = line.split()
                ref = Ref(book, int(c), int(v))
                if ref in kept or ref in rejected or partition(book) != split:
                    raise ValueError(f"Wrong address {ref}")
                rejected.add(ref)
                reasons = {code.split("-")[0] for code in flags}
                why[next(code for code in PRIORITY if code in reasons)] += 1
        print(split, len(kept), why.total(), *(why[k] for k in PRIORITY))
    return rejected


def offsets(main: Positions, others: Iterable[Positions]) -> Iterator[tuple[int, int]]:
    """Look for consecutive verse numbers suggesting the same one-position shift."""
    votes: dict[int, Counter[int]] = defaultdict(Counter)
    for other in others:
        for w, where in main.items():
            above = other.get(w, [])
            if len(where) == 1 and len(above) == 1:
                votes[where[0]][above[0] - where[0]] += 1
    for d in (-1, 1):
        hints = {v for v, c in votes.items() if c[d] >= 2 and c[d] > c[0]}
        for v in sorted(hints):
            if v + 1 in hints:
                yield v, d


def inspect(omitted: set[Ref]) -> None:
    """Detect possible offsets in the numbered originals before any exclusions."""
    chapters: dict[tuple[str, int], dict[str, Positions]] = defaultdict(dict)
    seen: set[Ref] = set()
    for edition in EDITIONS:
        for k, v in verses(edition).items():
            seen.add(k)
            words = chapters[k[:2]].setdefault(edition, {})
            for w in re.findall(r"[a-z]+", " ".join(v.tokens).casefold()):
                words.setdefault(w, []).append(k.verse)
    retained = {item.ref for split in SPLITS for item in rows(split)}
    if retained | omitted != seen:
        raise ValueError("Different source coverage")
    print("source union", len(seen), "kept", len(retained), "removed", len(omitted))
    for (book, c), column in chapters.items():
        for ed, pos in column.items():
            for v, d in offsets(
                pos, (others for name, others in column.items() if name != ed)
            ):
                print(
                    "adjacent drift",
                    ed,
                    book,
                    c,
                    v,
                    v + 1,
                    d,
                    "omitted" if Ref(book, c, v) in omitted else "kept",
                )


def training() -> None:
    """Describe the amount of wording shared at one address, only in training."""
    same: Counter[tuple[str, str]] = Counter()
    interval: Counter[tuple[str, str]] = Counter()
    disjoint: Counter[tuple[str, str]] = Counter()
    print("pair equal shared8 disjoint")
    pairs = tuple(combinations(EDITIONS, 2))
    for r in rows("train"):
        w = {k: letters(val) for k, val in r.text.items()}
        sets = {k: set(t) for k, t in w.items()}
        parts = {k: {key for _, key in windows(t, MINIMUM)} for k, t in w.items()}
        for a, b in pairs:
            same[(a, b)] += w[a] == w[b]
            interval[(a, b)] += not parts[a].isdisjoint(parts[b])
            disjoint[(a, b)] += sets[a].isdisjoint(sets[b])
    for a, b in pairs:
        key = a, b
        print(a, b, same[key], interval[key], disjoint[key])


def counts(panel: list[Match]) -> tuple[int, ...]:
    """Count both addresses and individual texts with an earlier witness."""
    hits = Counter(h.edition for h in panel)
    return len({h.row for h in panel}), len(panel), *(hits[e] for e in EDITIONS)


def reuse(split: str, source: str) -> None:
    """Use the length in projected words to flag complete occurrences."""
    sizes = {(v.row, v.edition): len(v.words) for v in projected(split)}
    hits = list(overlaps(split, source))
    print(split, source, "any", *counts(hits))
    print(
        split,
        source,
        "full",
        *counts([h for h in hits if h.count == sizes[(h.row, h.edition)]]),
    )
    print(split, source, "16+", *counts([h for h in hits if h.count >= 16]))


def run(*, books: bool) -> None:
    """Report the numbers behind the corpus guide."""
    print("split kept omitted", *PRIORITY)
    inspect(excluded())
    training()
    print("split source subsample addresses texts", *EDITIONS)
    reuse("dev", "train")
    reuse("test", "train")
    reuse("test", "dev")
    if books:
        reuse("dev", "pg19")
        reuse("test", "pg19")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    run(books=parser.parse_args().books)
