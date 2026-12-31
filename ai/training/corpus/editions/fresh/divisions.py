"""Check numbering against the original inventory and four other editions."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions import lookup
from ai.training.corpus.editions.lookup import Ref

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from pathlib import Path

    from ai.training.corpus.editions.fresh.source import Verses

WITNESSES = ("asv", "bsb", "dby", "web")
type Flags = dict[Ref, set[str]]
type Positions = dict[str, int]


class Alert(NamedTuple):
    """Record a candidate verse and a displacement suggested by the witnesses."""

    ref: Ref
    edition: str
    other: int
    displaced: int
    same: int


def inventory(original: set[Ref], supplied: dict[str, set[Ref]]) -> Flags:
    """Drop whole chapters with different numbers and guard adjoining boundaries."""
    flags: Flags = defaultdict(set)
    changed: set[tuple[str, int]] = set()
    for edition, refs in supplied.items():
        for r in original - refs:
            flags[r].add(f"missing-{edition}")
        for r in refs - original:
            flags[r].add("extra")
        changed.update(r[:2] for r in original ^ refs)
    ordered = sorted(original, key=Ref.key)
    first = {r[:2]: r for r in reversed(ordered)}
    last = {r[:2]: r for r in ordered}
    for r in ordered:
        book, c, _ = r
        if r[:2] in changed:
            flags[r].add("chapter")
        if first[r[:2]] == r and (book, c - 1) in changed:
            flags[r].add("adjacent")
        if last[r[:2]] == r and (book, c + 1) in changed:
            flags[r].add("adjacent")
    for final in {r.book: r for r in ordered}.values():
        flags[final].add("final")
    return flags


def unique(verses: Iterable[tuple[int, Sequence[str]]]) -> Positions:
    """Locate runs of letters that occur once in the supplied rows of a chapter."""
    positions: Positions = {}
    for verse, tokens in verses:
        for word in re.findall(r"[a-z]+", " ".join(tokens).casefold()):
            positions[word] = 0 if word in positions else verse
    return {word: v for word, v in positions.items() if v}


def offsets(
    main: Positions, witnesses: Iterable[Positions]
) -> Iterator[tuple[int, int, int, int]]:
    """Find shared material crossing a boundary or displaced on consecutive rows."""
    votes: Counter[tuple[int, int]] = Counter()
    adjacent: set[tuple[int, int]] = set()
    for other in witnesses:
        counts = Counter((i, other[w]) for w, i in main.items() if w in other)
        votes.update(counts)
        adjacent.update(
            (i, j) for (i, j), n in counts.items() if abs(i - j) == 1 and n >= 2
        )
    peaks = {
        (i, j) for (i, j), n in votes.items() if i != j and n >= 2 and n > votes[(i, i)]
    }
    consecutive = {
        (i, j) for i, j in peaks if (i + 1, j + 1) in peaks or (i - 1, j - 1) in peaks
    }
    for i, j in sorted(adjacent | consecutive):
        yield i, j, votes[(i, j)], votes[(i, i)]


def inspect(
    split: str,
    baseline: Path,
    tables: dict[str, Verses],
    flags: Flags,
) -> Iterator[Alert]:
    """Use the original retained rows and keep the study pairs out of this check."""
    records = lookup.rows(split, WITNESSES, baseline)
    for (book, c), group in groupby(records, key=lambda row: row.ref[:2]):
        chapter = list(group)
        first = chapter[0].ref
        if first in flags and "chapter" in flags[first]:
            continue
        witnesses = [
            unique((row.ref.verse, row.text[e]) for row in chapter) for e in WITNESSES
        ]
        for edition, table in tables.items():
            main = unique((row.ref.verse, table[row.ref].tokens) for row in chapter)
            for i, j, displaced, same in offsets(main, witnesses):
                yield Alert(Ref(book, c, i), edition, j, displaced, same)
