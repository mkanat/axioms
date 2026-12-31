"""Locate the original one-difference alignments again, independent of C++."""

from __future__ import annotations

import mmap
import sys
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
TRANSFER = Struct("<23I")
REPLY = Struct("<7I")
WITNESS = Struct("<5I")
BALLOT = Struct("<210I")
type Words = tuple[int, ...]


def mapped(path: Path) -> mmap.mmap:
    """Map the file without copying it or changing its contents."""
    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise ValueError("Expected unsigned four-byte little-endian words")
    with path.open("rb") as file:
        return mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)


def table(path: Path) -> memoryview[int]:
    """Read the four-byte positions as integers."""
    return memoryview(mapped(path)).cast("I")


def through_end(text: memoryview[int], first: int, length: int) -> Words:
    """Pad the continuation with zeros after the first paragraph boundary."""
    words = []
    for p in range(first, first + length):
        w = text[p]
        if not w:
            break
        words.append(w)
    return tuple(words) + (0,) * (length - len(words))


class Opening(NamedTuple):
    """Visible cut and paragraph location without any future words."""

    i: int
    row: int
    p: int
    words: Words


class Corpus:
    """Identify openings by request numbers and separate the rehearsal."""

    def __init__(self, name: str, *, root: Path = ROOT) -> None:
        """Use the same article ordering inside each partition."""
        self.name = name
        self.pilot = name == "pilot"
        self.split = "dev" if self.pilot else name
        self.base = root / "prose" / "pilot" if self.pilot else root
        self.dir = self.base / "prose" / self.split
        joint = root / "prose" / "joint"
        self.source = joint / "exchange" / name
        self.output = joint / "carry" / name
        self.work = joint / "carry" / "check" / name
        self.starts = table(self.dir / "starts")
        self.text = table(self.dir / "text")

    def first(self, row: int) -> int:
        """Request numbers leave out the two initial zeros and all earlier Ends."""
        return self.starts[row] - row - 2

    def opening(self, i: int) -> Opening:
        """Return the author words visible so far."""
        row = bisect_right(range(len(self.starts)), i, key=self.first) - 1
        p = i + row + 2
        words = tuple(self.text[self.starts[row] : p + 1])
        if not words or 0 in words:
            raise ValueError(f"Bad opening at {i}")
        return Opening(i, row, p, words)


class Source(NamedTuple):
    """Physical training site, changed Masses, and up to eighteen ordinary words."""

    p: int
    d: int
    x: int
    y: int
    article: int
    raw: Words

    @property
    def marked(self) -> Words:
        """Use negative addresses in the original whole election."""
        return tuple(-self.d if w == self.y else w for w in self.raw[:6])

    @property
    def mask(self) -> int:
        """Identify every marked position in the original reply."""
        return sum(1 << k for k, w in enumerate(self.marked) if w < 0)


class Training:
    """Find all qualifying occurrences by two intact alternatives."""

    def __init__(self, c: Corpus, *, indexed: bool = False) -> None:
        """Preserve physical source order regardless of the enumeration method."""
        self.pilot = c.pilot and not indexed
        index = c.base / "links" / "index"
        self.raw = mapped(index / "text")
        self.text = memoryview(self.raw).cast("I")
        self.starts = table(index / "starts")
        self.pages = table(c.base / "prose" / "train" / "pages")
        self.counts = table(index / "counts")
        self.posts = self.text[:0]
        if not self.pilot:
            self.posts = table(index / "positions")
            if self.counts[-1] != len(self.posts):
                raise ValueError("Training index has the wrong number of positions")

    def occurrences(self, words: Words) -> memoryview[int]:
        """Read a contiguous projection sorted first by the preceding Mass."""
        w = words[-1]
        if w + 1 >= len(self.counts):
            return self.posts[:0]
        lo, hi = self.counts[w : w + 2]
        for d, mass in enumerate(reversed(words[:-1]), 1):

            def before(p: int, offset: int = d) -> int:
                return self.text[p - offset]

            lo = bisect_left(self.posts, mass, lo, hi, key=before)
            hi = bisect_right(self.posts, mass, lo, hi, key=before)
        return self.posts[lo:hi]

    def indexed(self, q: Words) -> set[int]:
        """Stop at the first affordable pair of disjoint projections."""
        seen: list[tuple[int, int, memoryview[int]]] = []
        for start in reversed(range(max(0, len(q) - 32), len(q))):
            for end in range(min(len(q), start + 3), start, -1):
                sites = self.occurrences(q[start:end])
                if len(sites) > 1024:
                    break
                for other, stop, positions in seen:
                    if end <= other and len(sites) + len(positions) <= 1024:
                        return {p + 1 - end for p in sites} | {
                            p + 1 - stop for p in positions
                        }
                seen.append((start, end, sites))
        raise ValueError("No affordable disjoint projections")

    def scan(self, q: Words) -> set[int]:
        """Scan the rehearsal directly for both halves of the original alignment."""
        mid = len(q) // 2
        positions: set[int] = set()
        for i, part in ((0, q[:mid]), (mid, q[mid:])):
            if not part:
                raise ValueError("Expected two nonempty halves")
            needle = array("I", part).tobytes()
            start = 0
            while (at := self.raw.find(needle, start)) >= 0:
                if at % 4 == 0:
                    positions.add(at // 4 - i)
                start = at + 1
        return positions

    def inspect(self, prompt: Words, n: int) -> list[Source]:
        """Check physical word identities, boundary and maximum length again."""
        if not 3 <= n <= len(prompt):
            raise ValueError("Bad length for a one-difference match")
        q = prompt[-n:]
        candidates = self.scan(q) if self.pilot else self.indexed(q)
        results = []
        for begin in sorted(candidates):
            p = begin + n - 1
            if begin < 2 or p >= len(self.text) or self.text[p] != q[-1]:
                continue
            trial = tuple(self.text[begin : p + 1])
            if 0 in trial:
                continue
            changed = [k for k, w in enumerate(trial) if q[k] != w]
            if len(changed) > 1:
                continue
            if not changed or not changed[0]:
                raise ValueError("Literal width too large for this alignment")
            if len(prompt) > n and prompt[-n - 1] == self.text[begin - 1]:
                raise ValueError("A wider alignment is available")
            k = changed[0]
            row = bisect_right(self.starts, p) - 1
            raw = through_end(self.text, p + 1, 18)
            results.append(Source(p, n - k, q[k], trial[k], self.pages[row], raw))
        return results


class Evidence(NamedTuple):
    """Checked original transfer and its reconstructed training sites."""

    opening: Opening
    length: int
    src: list[Source]
    win: Source
    inserted: Words
    extra: int
    known: bool


def varied(sites: list[Source]) -> int:
    """Compare articles and Masses independently against the whole group."""
    return int(len({s.article for s in sites}) > 1) + 2 * int(
        len({s.y for s in sites}) > 1
    )


def reconstruct(t: Training, opening: Opening, row: Words) -> Evidence:
    """Verify that the original vote chose this site and this placement."""
    length = row[1]
    src = t.inspect(opening.words, length)
    if not src or len(src) != row[2]:
        raise ValueError(f"Missing sources at {opening.i}")
    counts = Counter(s.marked for s in src)
    top = max(counts.values())
    win = next(s for s in src if counts[s.marked] == top)
    if row[3:8] != (win.p, win.d, win.mask, win.x, win.y):
        raise ValueError(f"Changed donor or marks at {opening.i}")
    frequency = (
        t.counts[win.x + 1] - t.counts[win.x] if win.x + 1 < len(t.counts) else 0
    )
    if frequency != row[10]:
        raise ValueError(f"Changed frequency at {opening.i}")
    tied = int(sum(n == top for n in counts.values()) > 1)
    place = [s for s in src if (s.d, s.mask) == (win.d, win.mask)]
    exact = [s for s in src if s.marked == win.marked]
    if row[12:18] != (top, tied, len(place), varied(place), len(exact), varied(exact)):
        raise ValueError(f"Inconsistent transfer support at {opening.i}")
    inserted = tuple(win.x if w < 0 else w for w in win.marked)
    extra = win.raw.index(win.y) + 1
    if extra > 6 or inserted[extra - 1] != win.x:
        raise ValueError("Invalid return")
    return Evidence(opening, length, src, win, inserted, extra, bool(row[10]))


def inputs(c: Corpus) -> Iterator[Evidence]:
    """Reconstruct every accepted transfer in the earlier ledger in order."""
    t = Training(c)
    indexed = Training(c, indexed=True) if c.pilot else None
    previous = -1
    with (
        (c.source / "whole").open("rb") as archive,
        (c.source / "whole.replies").open("rb") as proposals,
    ):
        while data := archive.read(TRANSFER.size):
            row: Words = TRANSFER.unpack(data)
            if row[15] != 3:
                continue
            e = reconstruct(t, c.opening(row[0]), row)
            if (
                indexed is not None
                and indexed.inspect(e.opening.words, e.length) != e.src
            ):
                raise ValueError(f"Scan and index disagree at {e.opening.i}")
            if row[0] <= previous or proposals.read(REPLY.size) != REPLY.pack(
                row[0], *e.inserted
            ):
                raise ValueError("Out-of-order or different accepted transfer")
            previous = row[0]
            yield e
        if proposals.read(1):
            raise ValueError("Extra transfer in original ledger")
