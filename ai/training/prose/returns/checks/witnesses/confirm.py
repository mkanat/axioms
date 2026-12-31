"""Recount all winning groups using the training article and the full displaced Y."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import defaultdict
from itertools import chain
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, Protocol

from ai.training.prose.returns.checks.details import following, padded
from ai.training.prose.returns.checks.direct import (
    PAIR,
    Ballot,
    Pair,
    Site,
    ballot,
    spelled,
)
from ai.training.prose.returns.checks.grouping import DEST, SIZE, ledger
from ai.training.prose.returns.checks.preflight import BASES, mapped
from ai.training.prose.returns.checks.replay import PW, Tables, Text

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.prose.returns.checks.direct import Words

FOLDER = DEST / "witnesses"
EVIDENCE = Struct("<I48H")
SHARED = Struct("<6I")
STARTS = (10, 19, 28, 70, 79, 88)
GROUPS = ("position", "mass", "written")
ORDERS = ("whole", "column")


class Choice(NamedTuple):
    """The first winning origin and the complete final vote before fallback."""

    origin: int
    count: int
    flags: int
    actual: Words


class Numbers(NamedTuple):
    """Distinct pages and distinct complete Y tuples under the two eligibility rules."""

    sites: int
    pages: int
    marked: int
    marked_pages: int
    marked_y: int
    nominated: int
    nominated_pages: int
    nominated_y: int

    def crosses(self) -> int:
        """Report a pair of pages with different Y when both counts exceed one."""
        return int(self.marked_pages > 1) + 2 * int(self.marked_y > 1)


EMPTY = Numbers(0, 0, 0, 0, 0, 0, 0, 0)


class Member(NamedTuple):
    """A supporting site with, if present, the earlier donor phrase."""

    page: int
    y: Words
    marked: bool


def numbers(members: list[Member]) -> Numbers:
    """Count source sets, preserving multiple votes from a single article."""
    moved = [b for b in members if b.marked]
    named = [b for b in members if b.y]
    return Numbers(
        len(members),
        len({b.page for b in members}),
        len(moved),
        len({b.page for b in moved}),
        len({b.y for b in moved}),
        len(named),
        len({b.page for b in named}),
        len({b.y for b in named}),
    )


def mask(b: Ballot) -> tuple[bool, ...]:
    """Record which positions are marked before reading their spellings."""
    return tuple(k < 0 for k in b.key)


class Reading(Protocol):
    """Training positions, their article boundaries and the visible prefix."""

    words: memoryview[int]
    rows: memoryview[int]

    @property
    def pages(self) -> Sequence[int]:
        """Identify the article of each training row."""
        ...

    def prefix(self, i: int) -> Words:
        """Return the prompt through the selected opening."""
        ...


class Voters:
    """Recover each site vote and the final surviving groups at an active request."""

    def __init__(
        self, text: Reading, i: int, sites: Words, pairs: dict[int, list[Pair]]
    ) -> None:
        """Reconstruct all marked contributions and every untouched continuation."""
        self.text = text
        self.i = i
        self.by_origin: dict[int, Ballot] = {}
        self.by_words: dict[Words, list[Ballot]] = defaultdict(list)
        self.marked: list[Ballot] = []
        self.members: dict[int, Member] = {}
        self.counts: dict[Words, Numbers] = {}
        prompt = text.prefix(i)
        for p in sites:
            if p in pairs:
                d = Site(i, p, (), following(text.words, p, 10), 0)
                b = ballot(d, pairs.pop(p), "joined")
            else:
                raw = padded(following(text.words, p))
                b = Ballot(
                    Pair(i, p, 0, 0, 0, 0, 0, 0, 6, 0), raw, raw, ambiguous=False
                )
            self.by_origin[p] = b
            self.by_words[spelled(b.key, prompt)].append(b)
            if min(b.key) < 0:
                self.marked.append(b)
        if pairs:
            raise ValueError(("Pair without vote", i))

    def member(self, b: Ballot) -> Member:
        """Use actual paragraphs and earlier Y spellings, including clipped transfers."""
        a = b.pair
        if a.origin not in self.members:
            page = self.text.pages[bisect_right(self.text.rows, a.origin) - 1]
            y = tuple(self.text.words[a.y : a.y + a.v])
            begin = a.origin + 1 + a.h
            if y and tuple(self.text.words[begin : begin + a.v]) != y:
                raise ValueError(("Mismatched donor repetition", a))
            self.members[a.origin] = Member(page, y, min(b.key) < 0)
        return self.members[a.origin]

    def tallies(self, rows: list[Ballot]) -> Numbers:
        """Share counts across groups with identical contributors."""
        key = tuple(b.pair.origin for b in rows)
        if key not in self.counts:
            self.counts[key] = numbers([self.member(b) for b in rows])
        return self.counts[key]

    def count(self, method: str, c: Choice) -> Numbers:
        """Retain the supporters spelling the winner under its original grouping."""
        if not c.flags & 2:
            return EMPTY
        voters = self.by_words[c.actual]
        winner = self.by_origin[c.origin]
        if method == "position":
            voters = [b for b in voters if b.key == winner.key]
        if method == "mass":
            marks = mask(winner)
            voters = [b for b in voters if mask(b) == marks]
        n = self.tallies(voters)
        if not voters:
            raise ValueError(("No supporters", self.i, method, c))
        if (
            n.sites != c.count
            or voters[0].pair.origin != c.origin
            or not n.marked
            or self.member(voters[0]).marked != bool(c.flags & 1)
            or (n.marked == n.sites) != bool(c.flags & 128)
        ):
            raise ValueError(("Support mismatch", self.i, method, c, n))
        return n

    def original(self, c: Choice, n: Numbers) -> bytes:
        """Retain the original X width and offset but allow other columns to differ."""
        if not c.flags & 1:
            return b""
        p = self.by_origin[c.origin].pair
        same = [b for b in self.marked if (b.pair.x, b.pair.w) == (p.x, p.w)]
        at = [b for b in same if b.pair.h == p.h]
        placement = self.tallies(at)
        return SHARED.pack(
            self.i,
            n.sites,
            n.crosses(),
            len(at),
            placement.crosses(),
            len(same) - len(at),
        )


class Inputs:
    """Walk literal and alignment records once, scoring no author replies."""

    def __init__(self, base: Path, split: str) -> None:
        """Keep cursors for the different ledger layouts."""
        self.tables = Tables(base, split, "one")
        self.text = Text(base, split)
        self.next = 0
        self.offset = 0
        self.pair = 0

    def voters(self, i: int) -> Voters:
        """Find all witnesses and every candidate of the selected request."""
        t = self.tables
        for j in range(self.next, i):
            n = t.choice[8 * j + 1]
            if n <= 256 and t.choice[8 * j] >= 3:
                self.offset += n
        self.next = i
        size = t.choice[8 * i + 1]
        if size > 256 or t.choice[8 * i] < 3:
            raise ValueError(("Bad active request", i))
        sites = tuple(t.sites[self.offset : self.offset + size])
        data = t.pairs
        at = self.pair
        while at < len(data) and data[at] < i:
            at += PW
        pairs: dict[int, list[Pair]] = defaultdict(list)
        while at < len(data) and data[at] == i:
            p = Pair._make(PAIR.unpack_from(data, at * 4))
            pairs[p.origin].append(p)
            at += PW
        self.pair = at
        return Voters(self.text, i, sites, pairs)


def active(data: str, split: str) -> Iterator[tuple[Words, tuple[Choice, ...]]]:
    """Visit requests with any marked supporter of any of the six decisions."""
    for row in SIZE.iter_unpack(mapped(ledger(data, split))):
        if any(row[k + 2] & 2 for k in STARTS):
            yield (
                row,
                tuple(
                    Choice(row[k], row[k + 1], row[k + 2], row[k + 3 : k + 9])
                    for k in STARTS
                ),
            )


def target(data: str, split: str, role: str) -> Path:
    """Keep all outputs private to this independent check."""
    return FOLDER / f"{data}.{split}.{role}"


def issue(data: str, split: str) -> None:
    """Write only support counts and the two independent placement reports."""
    FOLDER.mkdir(exist_ok=True, parents=True)
    src = Inputs(BASES[data], split)
    processed = 0
    with TemporaryDirectory(dir=FOLDER) as directory:
        paths = [Path(directory) / role for role in ("counts", *ORDERS)]
        with (
            paths[0].open("wb") as counts,
            paths[1].open("wb") as whole,
            paths[2].open("wb") as column,
        ):
            for row, choices in active(data, split):
                voters = src.voters(row[0])
                totals = [voters.count(GROUPS[k % 3], c) for k, c in enumerate(choices)]
                counts.write(EVIDENCE.pack(row[0], *chain.from_iterable(totals)))
                whole.write(voters.original(choices[0], totals[0]))
                column.write(voters.original(choices[3], totals[3]))
                processed += 1
        for path in paths:
            path.replace(target(data, split, path.name))
    print(data, split, processed, "openings with any transfer in a winning group")


def compare(data: str, split: str) -> None:
    """Compare all six fields per issued request with the two separate parent ledgers."""
    parent = BASES[data] / "prose" / "returns" / "support"
    for role in ORDERS:
        ours = target(data, split, role).read_bytes()
        theirs = (parent / f"{split}.{role}").read_bytes()
        if ours != theirs:
            for a, b in zip(
                SHARED.iter_unpack(ours), SHARED.iter_unpack(theirs), strict=True
            ):
                if a != b:
                    raise ValueError(("Different support", role, a, b))
            raise ValueError("Different report lengths")
        print(data, split, role, len(ours) // SHARED.size, "position records match")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["issue", "compare"])
    parser.add_argument("data", choices=BASES)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    if args.data != "full" and args.split == "test":
        parser.error("The pilot and introductions use development only")
    (issue if args.step == "issue" else compare)(args.data, args.split)
