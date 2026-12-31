"""Check every listed six-position reply and sample openings for the signed study."""

from __future__ import annotations

from array import array
from bisect import bisect_left, bisect_right
from collections import Counter
from heapq import nsmallest
from random import Random
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.overlap.audit import STEP, UNAVAILABLE, numbers
from ai.training.prose.overlap.pairs.audit import complete
from ai.training.prose.overlap.pairs.prepare import SIX, Opening, assign, authors
from ai.training.prose.overlap.run import query

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.audit import Records
    from ai.training.prose.overlap.pairs.audit import Answer


class Ledger(NamedTuple):
    """A sealed list of reported openings and the specified default writer."""

    name: str
    path: Path
    fallback: str


LEDGER = Struct("<7I")
CAP = 65_536
BATCH = 12_000_000
COLUMNS = (
    "listed",
    "abstain",
    "short",
    "complete",
    "absent",
    "earlier",
    "opening",
    "unsupplied",
    "both_complete",
    "exact",
    "author_absent",
    "exact_absent",
    "exact_unsupplied",
    "eligible",
)


class Prior:
    """Observe each completed six only once, resetting at the next article."""

    def __init__(self, data: Records) -> None:
        """Keep a single article in memory, in reading order."""
        self.data = data
        self.pages = numbers(data.root / "prose" / data.split / "pages")
        self.known: dict[Answer, int] = {}
        self.sites: array[int] = array("I")
        self.page = self.row = self.start = -1

    def check(self, row: int, pos: int, reply: Answer) -> str:
        """First appearance in supplied prose, never using later positions."""
        starts, text = self.data.starts, self.data.text
        if self.page != self.pages[row]:
            self.page = self.pages[row]
            self.row = bisect_left(self.pages, self.page)
            self.start = starts[self.row]
            self.known.clear()
        while self.row <= row:
            stop = pos + 1 if self.row == row else starts[self.row + 1] - 1
            for j in range(self.start, stop - 5):
                self.known.setdefault(tuple(text[j : j + 6]), j)
            if self.row == row:
                self.start = max(self.start, stop - 5)
                break
            self.row += 1
            self.start = starts[self.row]
        p = self.known.get(reply, 0)
        self.sites.append(p)
        if not p:
            return "unsupplied"
        return "earlier" if p < starts[row] else "opening"


def replies(path: Path) -> Iterator[tuple[int, Answer]]:
    """Stream a sorted sparse ledger, rejecting partial records or repeated IDs."""
    last = -1
    with path.open("rb") as stream:
        while raw := stream.read(16_384 * LEDGER.size):
            for row in LEDGER.iter_unpack(raw):
                if row[0] <= last:
                    raise ValueError("Unordered reply ledger")
                last = row[0]
                yield last, row[1:]


def verify(train: Path, raw: Path, found: Path) -> None:
    """Read each training witness in full, in one bounded pass."""
    size = train.stat().st_size // 4
    bins = [array("Q") for _ in range(0, size, STEP)]
    expected, positions = numbers(raw), numbers(found)
    if len(expected) != 6 * len(positions):
        raise ValueError("Wrong number of six-position replies")
    for i, p in enumerate(positions):
        if p:
            bins[p // STEP].append((p << 32) | (6 * i))
    with train.open("rb") as stream:
        for i, group in enumerate(bins):
            if not group:
                continue
            lo = i * STEP
            stream.seek(4 * lo)
            text = memoryview(stream.read(4 * (STEP + 5))).cast("I")
            for packed in group:
                j, p = packed & UNAVAILABLE, (packed >> 32) - lo
                if text[p : p + 6] != expected[j : j + 6]:
                    raise ValueError("Mismatch at a retrieved training position")
    print("verified answers", sum(map(len, bins)), "of", len(positions), flush=True)


def collect(data: Records, ledgers: list[Ledger], work: Path) -> None:
    """Stream complete sixes through the same direct search as for authors."""
    text = data.train / "text"
    vocabulary = (data.root / "prose" / data.split / "letters").stat().st_size
    raw, found = work / "input", work / "found"
    with (work / "positions").open("wb") as out:
        group = bytearray()

        def flush() -> None:
            if group:
                raw.write_bytes(group)
                group.clear()
                query(raw, found, data.root)
                verify(text, raw, found)
                out.write(found.read_bytes())

        for source in ledgers:
            for rid, words in replies(source.path):
                if rid >= len(data.six) or (
                    words[0] != UNAVAILABLE and max(words) >= vocabulary
                ):
                    raise ValueError("Request or Mass ID out of range")
                if complete(words):
                    group.extend(SIX.pack(*words))
                    if len(group) >= SIX.size * BATCH:
                        flush()
        flush()


def eligible(
    data: Records,
    path: Path,
    evidence: Iterator[int],
    tally: Counter[str],
    prior: Prior,
) -> Iterator[tuple[int, int, Answer, int]]:
    """Count full-split outcomes, emitting all cuts eligible by visible length."""
    first = [p - i - 2 for i, p in enumerate(data.starts)]
    for rid, words in replies(path):
        row = bisect_right(first, rid) - 1
        tally["listed"] += 1
        if complete(words):
            seen = next(evidence)
            tally["complete"] += 1
            tally["absent"] += not seen
            pos = rid + row + 2
            source = "training" if seen else prior.check(row, pos, words)
            tally[source] += 1
            author = data.six[rid]
            if author != UNAVAILABLE:
                exact = tuple(data.text[pos + 1 : pos + 7]) == words
                if exact and seen != author:
                    raise ValueError("Identical replies got different first witnesses")
                tally["both_complete"] += 1
                tally["author_absent"] += not author
                tally["exact"] += exact
                tally["exact_absent"] += exact and not author
                tally["exact_unsupplied"] += exact and source == "unsupplied"
        else:
            seen = UNAVAILABLE
            tally["abstain" if words[0] == UNAVAILABLE else "short"] += 1
        if rid - first[row] >= 4:
            tally["eligible"] += 1
            yield rid, row, words, seen


def sample(
    data: Records, source: Ledger, work: Path, evidence: Iterator[int]
) -> list[Opening]:
    """Draw up to 65,536 eligible cuts independently of the reply values."""
    rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    tally: Counter[str] = Counter()
    prior = Prior(data)
    selected = nsmallest(
        CAP,
        eligible(data, source.path, evidence, tally, prior),
        key=lambda _: rng.getrandbits(64),
    )
    cuts: list[Opening] = []
    sites: array[int] = array("I")
    work.mkdir()
    with (work / "emitted").open("wb") as out:
        for rid, row, words, seen in sorted(selected):
            pos = rid + row + 2
            left = tuple(data.text[pos - 4 : pos + 1])
            cuts.append(Opening(rid, row, prior.pages[row], left))
            out.write(SIX.pack(*words))
            sites.append(seen)
    (work / "emitted.six").write_bytes(sites.tobytes())
    (work / "earlier").write_bytes(prior.sites.tobytes())
    print("ledger", source.name, source.fallback)
    print(*COLUMNS)
    print(*(tally[k] for k in COLUMNS))
    assign(cuts, work)
    authors(data, work, cuts)
    return cuts
