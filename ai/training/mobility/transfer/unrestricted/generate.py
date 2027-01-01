"""Count unrestricted three-position substitutions and draw blind review samples."""

from __future__ import annotations

import random
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate, combinations, islice
from math import comb
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.mobility.pg19 import PG, TRAIN
from ai.training.mobility.transfer.compose.books.generate import (
    Row,
    eligible,
    fingerprint,
    mapping,
    titles,
)
from ai.training.mobility.transfer.single.encode import digest

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
WORK = Path("tmp/mobility-unfiltered")
type Location = tuple[str, int]
type Span = tuple[int, ...]


class Source(NamedTuple):
    """A paragraph and number of replaceable positions."""

    doc: str
    number: int
    count: int


class Draw(NamedTuple):
    """One reviewed output or a control, with all indices zero-based."""

    panel: str
    draw: int
    doc: str
    number: int
    edits: Span


class Inventory:
    """Separate title coverage, paragraph coverage and the number of outputs."""

    def __init__(self) -> None:
        """Start empty."""
        self.rows = Counter[str]()
        self.books = defaultdict[(str, set[str])](set)
        self.choices = Counter[str]()

    def record(self, doc: str, key: str, ways: int) -> None:
        """Count a paragraph with many choices only once for coverage."""
        if ways:
            self.rows[key] += 1
            self.books[key].add(doc)
            self.choices[key] += ways

    def count(self, doc: str, group: str, n: int) -> None:
        """Count every possible choice of zero through three changes."""
        for k in range(4):
            self.record(doc, f"{group}{k}", comb(n, k))

    def save(self) -> None:
        """Store exact totals, with k=0 meaning the original input."""
        with (HERE / "coverage.tsv").open("w", encoding="utf-8") as f:
            print("group\tbooks\tparagraphs\tchoices", file=f)
            for key in sorted(self.rows):
                print(
                    key,
                    len(self.books[key]),
                    self.rows[key],
                    self.choices[key],
                    file=f,
                    sep="\t",
                )


def known() -> set[bytes]:
    """Use the same complete training paragraphs as the earlier count."""
    n = 0
    seen = set()
    with TRAIN.open(encoding="utf-8") as training:
        while n < 100_000_000:
            t = next(training).split()
            n += len(t)
            if eligible(t):
                seen.add(fingerprint(t))
    if n != 100_000_002:
        raise ValueError(n)
    return seen


def distinct(
    doc: str, number: int, words: list[str], positions: Span, counts: Inventory
) -> Row | None:
    """Drop only novelty, preserving the exact earlier within-title priority."""
    types = adjacent = 0
    best = None
    for i, j, k in combinations(positions, 3):
        if len({words[i], words[j], words[k]}) < 3:
            continue
        types += 1
        if j - i == 1 or k - j == 1:
            adjacent += 1
            candidate = Row(doc, number, i, j, k, 0)
            if best is None or candidate.rank() < best.rank():
                best = candidate
    counts.record(doc, "distinct", types)
    counts.record(doc, "adjacent", adjacent)
    return best


def tokens(doc: str) -> Iterator[tuple[int, list[str]]]:
    """Read one supplied paragraph at a time."""
    with (PG / "parts" / doc).open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            yield i, line.split()


def positions(words: list[str], fixed: dict[str, str]) -> Span:
    """Find all replaceable occurrences, including repeated words."""
    return tuple(i for i, w in enumerate(words) if w in fixed)


def closest(
    by_doc: dict[str, set[int]], fixed: dict[str, str], counts: Inventory
) -> list[Row]:
    """Keep the closest distinct triple per title, including previously seen pairs."""
    winners = []
    for doc, selected in by_doc.items():
        best = None
        for number, words in tokens(doc):
            if number in selected:
                row = distinct(doc, number, words, positions(words, fixed), counts)
                if row and (best is None or row.rank() < best.rank()):
                    best = row
        if best is not None:
            winners.append(best)
    return winners


def census(fixed: dict[str, str]) -> tuple[list[Source], list[Source], list[Row]]:
    """Enumerate the raw and earlier short populations before choosing edits."""
    counts = Inventory()
    training = known()
    raw = []
    complete = []
    copies = Counter[bytes]()
    for doc in titles():
        for number, words in tokens(doc):
            n = sum(w in fixed for w in words)
            counts.count(doc, "raw", n)
            if n >= 3:
                raw.append(Source(doc, number, n))
            if eligible(words):
                counts.count(doc, "complete", n)
                key = fingerprint(words)
                copies[key] += 1
                complete.append((key, Source(doc, number, n)))
    short = []
    by_doc = defaultdict[(str, set[int])](set)
    for key, src in complete:
        if copies[key] == 1 and key not in training:
            counts.count(src.doc, "short", src.count)
            if src.count >= 3:
                short.append(src)
                by_doc[src.doc].add(src.number)
    winners = closest(by_doc, fixed, counts)
    if counts.rows["short0"] != 526_570 or counts.rows["raw0"] != 2_743_963:
        raise ValueError(counts.rows)
    counts.save()
    return raw, short, winners


def pick(sources: list[Source], panel: str, n: int, seed: int) -> Iterator[Draw]:
    """Sample ranks before converting them to original token positions."""
    rng = random.Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Reproducible sampling.
    ends = (
        list(accumulate(comb(s.count, 3) for s in sources))
        if panel == "candidate"
        else []
    )
    for draw in range(n):
        if ends:
            rank = rng.randrange(ends[-1])
            index = bisect_right(ends, rank)
            src = sources[index]
            offset = rank - (ends[index - 1] if index else 0)
            edits = next(islice(combinations(range(src.count), 3), offset, None))
        else:
            src = rng.choice(sources)
            edits = tuple(sorted(rng.sample(range(src.count), 3)))
        yield Draw(panel, draw, src.doc, src.number, edits)


def roster(raw: list[Source], short: list[Source], winners: list[Row]) -> list[Draw]:
    """Resolve sampled indices against the source and include controls and singles."""
    requests = [
        *pick(short, "paragraph", 2000, 20270111),
        *pick(short, "candidate", 2000, 20270112),
        *pick(raw, "raw", 1500, 20270113),
    ]
    texts = lookup(requests)
    fixed = mapping()
    draws = []
    for r in requests:
        slots = positions(texts[(r.doc, r.number)], fixed)
        d = r._replace(edits=tuple(slots[i] for i in r.edits))
        draws.append(d)
        if r.panel in {"paragraph", "raw"}:
            draws.append(d._replace(panel=f"{r.panel}_control", edits=()))
        if r.panel == "paragraph" and r.draw < 1000:
            draws.extend(
                d._replace(panel=f"single{j}", edits=(i,))
                for j, i in enumerate(d.edits)
            )
    draws.extend(
        Draw("book", i, w.doc, w.line, (w.i, w.j, w.k)) for i, w in enumerate(winners)
    )
    return draws


def lookup(draws: list[Draw]) -> dict[Location, list[str]]:
    """Retrieve a selected set of whole paragraphs without changing spacing units."""
    needed = defaultdict[(str, set[int])](set)
    for d in draws:
        needed[d.doc].add(d.number)
    return {
        (doc, i): t for doc, rows in needed.items() for i, t in tokens(doc) if i in rows
    }


def output(words: list[str], edits: Span, fixed: dict[str, str]) -> str:
    """Substitute each requested position independently in original order."""
    if tuple(sorted(set(edits))) != edits:
        raise ValueError(edits)
    changed = words.copy()
    for i in edits:
        changed[i] = fixed[words[i]]
    return " ".join(changed)


def save(draws: list[Draw]) -> None:
    """Save coordinates and digests, keeping all bulk text out of the repository."""
    fixed = mapping()
    texts = lookup(draws)
    with (HERE / "draws.tsv").open("w", encoding="utf-8") as f:
        print("panel\tdraw\tdoc\trow\tedits\tlength\tmapped\tsource\tid", file=f)
        for d in draws:
            words = texts[(d.doc, d.number)]
            t = output(words, d.edits, fixed)
            print(
                d.panel,
                d.draw,
                d.doc,
                d.number,
                ",".join(map(str, d.edits)),
                len(words),
                len(positions(words, fixed)),
                digest(" ".join(words))[:20],
                digest(t)[:20],
                file=f,
                sep="\t",
            )


if __name__ == "__main__":
    save(roster(*census(mapping())))
