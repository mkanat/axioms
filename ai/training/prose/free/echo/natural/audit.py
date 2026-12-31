"""Verify all opportunities, positive training witnesses and article answers."""

from __future__ import annotations

import argparse
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.continue_text import writers
from ai.training.prose.free.echo.natural.cache import SITE, lookup, records
from ai.training.prose.free.echo.natural.cases import ANSWER, LAST, Evidence, Pair
from ai.training.prose.free.echo.natural.gather import Author, Corpus, issued
from ai.training.prose.free.echo.natural.run import target
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from pathlib import Path

    from ai.training.prose.live.names import Words


def enumerate_pairs(row: Words) -> Iterator[Pair]:
    """Visit all distances directly, checking how much is visible at each cut."""
    for j in range(1, len(row) - 2):
        for d in range(1, min(LAST, j) + 1):
            i = j - d
            if row[i] != row[j]:
                continue
            g = row[i : i + 6]
            other = row[j : j + 6]
            if len(g) < 6:
                continue
            if not any(d + k >= 6 and other[:k] == g[:k] for k in (3, 5)):
                continue
            m = max(k for k in range(7) if other[:k] == g[:k])
            yield Pair(
                j, d, len(other), m, not i or row[i - 1] != row[j - 1], row[i:j] + g
            )


class Direct:
    """Explicit occurrence lists for small corpora or one supplied article."""

    def __init__(self, rows: Iterable[Words], wanted: set[Words] | None = None) -> None:
        """Retain the start of each relevant triple in physical order."""
        text: array[int] = array("I", [0, 0])
        self.triples: dict[Words, list[int]] = {}
        self.known: dict[Words, tuple[list[int], int]] = {}
        for row in rows:
            for i in range(len(row) - 2):
                g = row[i : i + 3]
                if wanted is None or g in wanted:
                    self.triples.setdefault(g, []).append(len(text) + i)
            text.extend(row)
            text.append(0)
        self.text: Sequence[int] = text

    def find(self, g: Words) -> tuple[list[int], int]:
        """Compute the full distance set from pairs of actual starts."""
        if g not in self.known:
            starts = [
                p
                for p in self.triples.get(g[:3], ())
                if tuple(self.text[p : p + len(g)]) == g
            ]
            mask = 0
            for i, p in enumerate(starts):
                for j in range(i + 1, len(starts)):
                    d = starts[j] - p
                    if d > 31 or 0 in self.text[p : p + d]:
                        break
                    mask |= 1 << d
            self.known[g] = starts, mask
        return self.known[g]

    def answer(self, question: Words) -> Evidence:
        """Check the literal interval and each partial question at all starts."""
        d = len(question) - 6
        g = question[:6]
        sites, mask = self.find(g)
        _, left = self.find(g[:3])
        _, right = self.find(g[3:])
        exact = intact = three = five = 0
        alternatives: set[Words] = set()
        for p in sites:
            seq = tuple(self.text[p : p + len(question)])
            if len(seq) < len(question) or 0 in seq:
                continue
            three |= int(seq[d : d + 3] == g[:3])
            five |= int(seq[d : d + 5] == g[:5])
            if seq[d:] == g:
                exact = exact or p
                alternatives.add(seq)
                if seq == question:
                    intact = intact or p
        return Evidence(
            len(sites),
            sites[0] if sites else 0,
            mask,
            left,
            right,
            exact,
            intact,
            three,
            five,
            int(len(alternatives) > 1),
        )


def positions(base: Path, folder: Path, *, pilot: bool) -> None:
    """Check a fixed stride of distinct questions from individual triple postings."""
    index = base / "links" / "index"
    counts = memoryview(mapped(index / "counts")).cast("I")
    posts = memoryview(mapped(index / "positions")).cast("I")
    text = memoryview(mapped(index / "text")).cast("I")

    def before(p: int) -> tuple[int, int]:
        return (text[p - 1], text[p - 2]) if text[p - 1] else (0, 0)

    def sites(triple: Words) -> list[int]:
        x, y, z = triple
        if z + 1 >= len(counts):
            return []
        group = posts[counts[z] : counts[z + 1]]
        lo = bisect_left(group, (y, x), key=before)
        hi = bisect_right(group, (y, x), lo, key=before)
        return [p - 2 for p in group[lo:hi]]

    checked: Counter[str] = Counter()
    for i, (key, value) in enumerate(records(folder / "cache")):
        if not pilot and i % 1021:
            continue
        q = tuple(memoryview(key).cast("I")[1:])
        e = Evidence(*ANSWER.unpack(value))
        direct = Direct(())
        direct.text = text
        direct.triples = {g: sites(g) for g in (q[:3], q[3:6])}
        if direct.answer(q) != e:
            raise ValueError(("Different postings answer", q))
        checked["exact" if e.exact else "absent"] += 1
    print("Reconstructed from postings", dict(checked))


def direct_sites(
    rows: Iterable[Words], groups: set[Words]
) -> Iterator[tuple[int, int, int]]:
    """Enumerate all disjoint training sites, including short second sequences."""
    begin = 2
    for r, row in enumerate(rows):
        for i in range(len(row) - 5):
            if row[i : i + 6] in groups:
                for d in range(6, 32):
                    if row[i : i + 3] == row[i + d : i + d + 3]:
                        yield begin + i, d, r
        begin += len(row) + 1


def pilot_search(base: Path, folder: Path) -> None:
    """Reconstruct each positive and negative answer on the rehearsal."""
    saved = lookup(folder / "cache")
    words = memoryview(mapped(base / "links" / "index" / "text")).cast("I")
    starts = memoryview(mapped(base / "links" / "index" / "starts")).cast("I")
    direct = Direct(
        (tuple(words[starts[r] : starts[r + 1] - 1]) for r in range(len(starts) - 1)),
        {q[j : j + 3] for q in saved for j in (0, 3)},
    )
    for q, answer in saved.items():
        if direct.answer(q) != answer:
            raise ValueError(("Different pilot observation", q))
    sites = list(SITE.iter_unpack((folder / "cache" / "sites").read_bytes()))
    expected = direct_sites(
        (tuple(words[starts[r] : starts[r + 1] - 1]) for r in range(len(starts) - 1)),
        {q[:6] for q in saved},
    )
    if list(expected) != sites:
        raise ValueError("Different training sites")
    print("Pilot queries reconstructed", len(saved), "sites", len(sites))


class Audit:
    """Check each query against the evaluation text, and each training site."""

    def __init__(self, base: Path, split: str, folder: Path) -> None:
        """Open the same integer files plus the separate exposure check."""
        self.corpus = Corpus(base, split)
        self.records = records(folder)
        self.words = memoryview(mapped(base / "links" / "index" / "text")).cast("I")
        self.six = memoryview(mapped(base / "prose" / "overlap" / f"{split}.six")).cast(
            "I"
        )
        self.counts: Counter[str] = Counter()

    def verify(self, q: Words) -> Evidence:
        """Look up all reported training sites directly, including each gap."""
        key, value = next(self.records)
        if tuple(memoryview(key).cast("I")) != (len(q), *q):
            raise ValueError("Mismatched question")
        e = Evidence(*ANSWER.unpack(value))
        e.flags(len(q) - 6)
        if e.first:
            if tuple(self.words[e.first : e.first + 6]) != q[:6]:
                raise ValueError("Bad G")
            self.counts["seen"] += 1
        if e.exact:
            span = tuple(self.words[e.exact : e.exact + len(q)])
            if 0 in span or span[:6] != q[:6] or span[-6:] != q[:6]:
                raise ValueError("Bad exact witness")
            self.counts["exact"] += 1
        if e.intact:
            if tuple(self.words[e.intact : e.intact + len(q)]) != q:
                raise ValueError("Bad intact interval")
            self.counts["intact"] += 1
        return e

    def authors(self, folder: Path) -> None:
        """Reconstruct even the misses and early Ends at all eligible cuts."""
        t = self.corpus.book
        with (folder / "authors.tsv").open(encoding="ascii") as stream:
            for r, page in enumerate(t.pages):
                row = self.corpus.words(r)
                kind = self.corpus.kind(row)
                for m in enumerate_pairs(row):
                    a = Author(
                        page,
                        r,
                        kind,
                        int(not any(t.overlap[2 * r : 2 * r + 2])),
                        self.corpus.letters_in(m),
                        m.start,
                        m.d,
                        m.available,
                        m.matched,
                        int(m.head),
                    )
                    if a != Author.parse(next(stream)):
                        raise ValueError("Different author opportunity")
                    e = self.verify(m.proposed)
                    sites = [m.start - m.d]
                    if m.matched == 6:
                        sites.append(m.start)
                    for i in sites:
                        if not i:
                            continue
                        if self.six[t.starts[r] + i - r - 3] != e.first:
                            raise ValueError("Different exposure answer")
                        self.counts["exposure"] += 1
                    self.counts["opportunities"] += 1
            if next(stream, None) is not None:
                raise ValueError("Surplus author case")

    def panels(self, inputs: Path, folder: Path, *, pilot: bool) -> None:
        """Check all supplied article flags at each actual repeated six."""
        methods = [w.name for w in writers(pilot=pilot)]
        with (folder / "repeats.tsv").open(encoding="ascii") as stream:
            next(stream)
            for sample, q, row, drafts in issued(self.corpus, inputs, methods):
                article = None
                kind = self.corpus.kind(row)
                for tag, body in sorted(drafts.items()):
                    for m in enumerate_pairs(body):
                        if m.matched != 6:
                            continue
                        article = article or Direct(self.corpus.article(q))
                        h = article.answer(m.proposed).flags(m.d)
                        t = self.verify(m.proposed).flags(m.d)
                        expected = (
                            sample,
                            q.n,
                            tag,
                            m.start,
                            m.d,
                            *map(int, t),
                            *map(int, h),
                            kind,
                            self.corpus.letters_in(m),
                        )
                        if next(stream).split() != list(map(str, expected)):
                            raise ValueError("Different draft evidence")
                        self.counts["draft_pairs"] += 1
            if next(stream, None) is not None or next(self.records, None) is not None:
                raise ValueError("Unexpected extra records")


def audit(split: str, *, pilot: bool, postings: bool) -> None:
    """Apply the same full checks to the rehearsal and add exhaustive searches."""
    folder = target(split, pilot=pilot)
    base = home(pilot=pilot)
    if pilot:
        pilot_search(base, folder)
    task = Audit(base, split, folder)
    task.authors(folder)
    task.panels(base / "prose" / "free" / split, folder, pilot=pilot)
    print(dict(task.counts))
    if postings:
        positions(base, folder, pilot=pilot)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--postings", action="store_true")
    args = parser.parse_args()
    audit(args.split, pilot=args.pilot, postings=args.postings)
