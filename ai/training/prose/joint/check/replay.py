"""Reconstruct the pilot solely from the two raw token files and compare decisions."""

from __future__ import annotations

import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

BASE = Path("tmp/symbols/prose")
PILOT = BASE / "pilot"
REPLIES = BASE / "joint" / "pilot" / "dev.rows"
FILES = PILOT / "links"
HERE = Path(__file__).parent
SCRATCH = BASE / "joint" / "check"
MASK = Struct("<4I")
CHOICES = (
    "anchor",
    "end_pair",
    "cells",
    "counts",
    "together",
    "nearest",
    "present",
    "continuous",
    "priority",
    "reversed",
)
LITERAL = Struct("<I28x")
KEY = Struct("<II")
RESULT = Struct("<IHHBBH")
ROW_BYTES = KEY.size + RESULT.size * len(CHOICES)
LIMIT = 2048
WIDTH = 8
END = ""
type Words = tuple[str, ...]


class Record(NamedTuple):
    """A winning address, votes, total, rank, tie indicator and alternatives."""

    address: int = 0
    votes: int = 0
    total: int = 0
    rank: int = 0
    tie: int = 0
    choices: int = 0


class Entry(NamedTuple):
    """A use of a spelling in one unmodified training paragraph."""

    paragraph: Words
    index: int
    start: int


def read(path: Path) -> Iterator[Words]:
    """Keep all punctuation as supplied and fold case once."""
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield tuple(line.casefold().split())


class Training:
    """Address raw text by its Masses independently of the numeric posting files."""

    def __init__(self, rows: Iterable[Words]) -> None:
        """Create literal landmarks for up to three adjacent visible positions."""
        self.by_word: dict[str, list[Entry]] = defaultdict(list)
        self.pairs: set[Words] = set()
        self.triples: dict[Words, list[Entry]] = defaultdict(list)
        start = 2
        for paragraph in rows:
            if not paragraph or END in paragraph:
                raise ValueError("Each row must contain only ordinary Masses")
            for i, word in enumerate(paragraph):
                use = Entry(paragraph, i, start)
                self.by_word[word].append(use)
                if i:
                    self.pairs.add(paragraph[i - 1 : i + 1])
                if i >= 2:
                    self.triples[paragraph[i - 2 : i + 1]].append(use)
            start += len(paragraph) + 1

    def literal(self, prefix: Words) -> int:
        """Find the longest contiguous match anywhere in training."""
        if not prefix or prefix[-1] not in self.by_word:
            return 0
        if prefix[-2:] not in self.pairs:
            return 1
        width = 2
        for row, i, _ in self.triples.get(prefix[-3:], ()):
            n = 3
            while n < len(prefix) and n <= i and row[i - n] == prefix[-n - 1]:
                n += 1
            width = max(width, n)
        return width

    def anchor(self, prefix: Words, width: int) -> int:
        """Take the nearest least frequent permissible Mass, if any."""
        possible: list[tuple[int, int]] = []
        for d, word in enumerate(reversed(prefix[-WIDTH:]), 1):
            if d <= width + 1:
                continue
            count = len(self.by_word.get(word, ()))
            if 1 <= count <= LIMIT:
                possible.append((count, d))
        return min(possible)[1] if possible else 0


class Offer(NamedTuple):
    """One surviving placement and the signed distances it supports."""

    address: int
    mass: str
    matches: frozenset[int]
    mirrored: frozenset[int]


def offers(prefix: Words, d: int, entries: Iterable[Entry]) -> Iterator[Offer]:
    """Keep the final visible Mass and anchor fixed when reversing other symbols."""
    scope = range(1, min(WIDTH, len(prefix)) + 1)
    free = [j for j in scope if j not in {d, 1}]
    other = dict(zip(free, reversed(free), strict=True))
    other[1] = 1
    for paragraph, i, start in entries:
        s = i + d
        if s > len(paragraph):
            continue
        word = paragraph[s] if s < len(paragraph) else END
        matches = frozenset(
            j for j in scope if j != d and j <= s and paragraph[s - j] == prefix[-j]
        )
        mirrored = frozenset(
            j
            for j in scope
            if j != d and j <= s and paragraph[s - j] == prefix[-other[j]]
        )
        yield Offer(start + s, word, matches, mirrored)


def extent(matches: frozenset[int]) -> int:
    """Measure uninterrupted support extending left from the open position."""
    n = 0
    while n + 1 in matches:
        n += 1
    return n


def verdict(values: list[tuple[str, int]]) -> Record:
    """Use the earliest qualifying occurrence among all tied Masses."""
    if not values:
        return Record()
    votes = Counter(word for word, _ in values)
    greatest = max(votes.values())
    first = min(site for word, site in values if votes[word] == greatest)
    return Record(
        first,
        greatest,
        len(values),
        0,
        int(sum(n == greatest for n in votes.values()) > 1),
        len(votes),
    )


def ballots(rows: list[Offer]) -> tuple[Record, ...]:
    """Choose the highest rank globally before grouping the surviving observations."""
    unions: dict[str, set[int]] = defaultdict(set)
    for e in rows:
        unions[e.mass].update(e.matches)
    candidates: list[dict[int, list[tuple[str, int]]]] = [
        defaultdict(list) for _ in CHOICES
    ]
    for address, mass, matches, mirrored in rows:
        k, f, r = len(matches), extent(matches), len(mirrored)
        for rule, rank in enumerate(
            (
                1,
                int(f > 0),
                len(unions[mass]) if k else 0,
                int(k > 0),
                k,
                f,
                k if f else 0,
                WIDTH * f + k if f else 0,
                WIDTH * k + f,
                WIDTH * r + extent(mirrored),
            )
        ):
            if rank:
                candidates[rule][rank].extend(
                    [(mass, address)] * (k if rule == 3 else 1)
                )
    out = []
    for field_by_rank in candidates:
        rank = max(field_by_rank, default=0)
        v = verdict(field_by_rank[rank])
        out.append(v._replace(rank=rank))
    return tuple(out)


@dataclass
class Audit:
    """Collect coverage, silence and ties independently for each comparison."""

    cuts: int = 0
    aligned: int = 0
    offers: int = 0
    answers: Counter[str] = field(default_factory=Counter)
    ties: Counter[str] = field(default_factory=Counter)
    ends: Counter[str] = field(default_factory=Counter)

    def compare(self, data: bytes, d: int, choices: list[Offer]) -> None:
        """Fail on extra, absent or mismatched records."""
        start = self.aligned * ROW_BYTES
        if KEY.unpack_from(data, start) != (self.cuts, d):
            raise ValueError(f"Different selection at cut {self.cuts}")
        self.aligned += 1
        self.offers += len(choices)
        endings = {e.address for e in choices if e.mass == END}
        for i, (method, result) in enumerate(
            zip(CHOICES, ballots(choices), strict=True)
        ):
            got = Record(*RESULT.unpack_from(data, start + KEY.size + i * RESULT.size))
            if result != got:
                raise ValueError((self.cuts, method, result, got))
            self.answers[method] += bool(got.address)
            self.ties[method] += got.tie
            self.ends[method] += got.address in endings

    def report(self) -> None:
        """Summarize the pilot without looking at withheld answers."""
        print(
            self.cuts, "openings,", self.aligned, "anchors,", self.offers, "placements"
        )
        print("method answered tied End")
        for method in CHOICES:
            print(method, self.answers[method], self.ties[method], self.ends[method])


def verify_masks(masks: bytes, audit: Audit, choices: list[Offer]) -> None:
    """Check both internal position masks, including empty sets and End."""
    for i, e in enumerate(choices, start=audit.offers):
        a = sum(1 << (j - 1) for j in e.matches)
        b = sum(1 << (j - 1) for j in e.mirrored)
        if MASK.unpack_from(masks, i * MASK.size) != (audit.cuts, e.address, a, b):
            raise ValueError(
                f"Different distances at cut {audit.cuts}, placement {e.address}"
            )


def replay(masks: bytes) -> None:
    """Enumerate every opening and verify all six recorded fields per rule."""
    training = Training(read(FILES / "train.txt"))
    literal = (PILOT / "prose" / "literal" / "dev.one").read_bytes()
    data = REPLIES.read_bytes()
    audit = Audit()
    for row in read(FILES / "dev.txt"):
        for cut in range(1, len(row) + 1):
            prefix = row[:cut]
            width = training.literal(prefix)
            if LITERAL.unpack_from(literal, LITERAL.size * audit.cuts) != (width,):
                raise ValueError(f"Different literal width at cut {audit.cuts}")
            d = training.anchor(prefix, width)
            if d:
                choices = list(offers(prefix, d, training.by_word[prefix[-d]]))
                verify_masks(masks, audit, choices)
                audit.compare(data, d, choices)
            audit.cuts += 1
    if (
        len(masks) != MASK.size * audit.offers
        or len(literal) != LITERAL.size * audit.cuts
        or len(data) != ROW_BYTES * audit.aligned
    ):
        raise ValueError("Different number of records")
    audit.report()


if __name__ == "__main__":
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=SCRATCH) as temp:
        binary, output = Path(temp) / "print_masks", Path(temp) / "masks"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / "masks.cpp",
                "-o",
                binary,
            ],
            check=True,
        )
        subprocess.run([binary, PILOT, output], check=True)
        replay(output.read_bytes())
