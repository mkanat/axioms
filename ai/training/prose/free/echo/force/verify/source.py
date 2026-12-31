"""Read the common ledgers and search the training positions independently."""

from __future__ import annotations

import mmap
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator
    from contextlib import ExitStack


type Words = tuple[int, ...]

ROOT = Path("tmp/symbols")
PROSE = ROOT / "prose"
FORCE = PROSE / "free/echo/force"
MISSING = (2**32 - 1,) * 6


def same(label: object, actual: object, expected: object) -> None:
    """Fail on the first discrepancy, including when Python is optimized."""
    if actual != expected:
        raise ValueError((label, "actual", actual, "expected", expected))


class Files:
    """Read-only views, held for one pass and discarded together."""

    def __init__(self, stack: ExitStack, name: str) -> None:
        """Select one working set and check pressure before opening it."""
        same("byte order", sys.byteorder, "little")
        self.stack = stack
        self.pilot = name == "pilot"
        self.split = "dev" if self.pilot else name
        self.base = PROSE / "pilot" if self.pilot else ROOT
        self.folder = FORCE / name
        self.index = self.base / "links/index"
        self.prose = self.base / "prose"
        self.target = self.prose / self.split
        self.maps: list[mmap.mmap] = []
        self.checkpoint()

    def checkpoint(self) -> None:
        """Bound the resident working set and stop if the host is busy."""
        if self.pilot:
            return
        for kind, limit in (("memory", 3), ("io", 10)):
            path = Path("/proc/pressure") / kind
            if path.is_file():
                full = next(
                    line
                    for line in path.read_text(encoding="ascii").splitlines()
                    if line.startswith("full ")
                )
                if float(full.split()[1].split("=")[1]) >= limit:
                    raise BlockingIOError((kind, full))
        status = Path("/proc/self/status")
        if status.is_file():
            rss = next(
                int(line.split()[1])
                for line in status.read_text(encoding="ascii").splitlines()
                if line.startswith("VmRSS:")
            )
            if rss > 512 * 1024:
                for view in self.maps:
                    view.madvise(mmap.MADV_DONTNEED)

    def read(self, path: Path, *, stream: bool = False) -> memoryview[int]:
        """Never read ahead across a large, sparsely queried training table."""
        with path.open("rb") as source:
            if not path.stat().st_size:
                return memoryview(b"").cast("I")
            view = self.stack.enter_context(
                mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ)
            )
        view.madvise(mmap.MADV_SEQUENTIAL if stream else mmap.MADV_RANDOM)
        self.maps.append(view)
        return self.stack.enter_context(memoryview(view).cast("I"))


def padded(words: Words, length: int) -> Words:
    """Include any early End and keep every following field at zero."""
    part = words[:length]
    if 0 in part:
        part = part[: part.index(0)]
    return part + (0,) * (length - len(part))


class Candidate(NamedTuple):
    """An earlier six and the hypothetical span through its full return."""

    d: int
    head: bool
    span: Words

    @property
    def g(self) -> Words:
        """The fully visible earlier Collection."""
        return self.span[:6]

    @property
    def gap(self) -> Words:
        """No intervening tokens for consecutive or overlapping starts."""
        return self.span[6 : self.d]


class Opening(NamedTuple):
    """Positions identify a visible cut. No suffix or row length is supplied."""

    n: int
    row: int
    prefix: Words
    h: int
    candidates: tuple[Candidate, ...]


def openings(files: Files) -> Iterator[Opening]:
    """Find candidates from prior equal final Masses on a forward stream."""
    text = files.read(files.target / "text", stream=True)
    same("leading End", tuple(text[:2]), (0, 0))
    seen: dict[int, list[int]] = defaultdict(list)
    words: list[int] = []
    n = row = 0
    for pos in range(2, len(text)):
        x = text[pos]
        if not x:
            same("request offset", pos - 2 - row, n)
            row += 1
            words.clear()
            seen.clear()
            if row % 8192 == 0:
                files.checkpoint()
            continue
        words.append(x)
        end = len(words)
        previous = seen[x]
        if previous and end >= 6 and end - previous[-1] <= 30:
            for h in (3, 5):
                suffix = words[-h:]
                groups: tuple[list[Candidate], list[Candidate]] = ([], [])
                for old in reversed(previous):
                    d = end - old
                    if d > 30 or old < h:
                        break
                    i = old - h
                    if d + h >= 6 and words[i:old] == suffix:
                        head = i == 0 or words[i - 1] != words[end - h - 1]
                        span = tuple(words[i:] + words[old : i + 6])
                        groups[int(d >= 6)].append(Candidate(d, head, span))
                for group in groups:
                    if group:
                        yield Opening(n, row, tuple(words), h, tuple(group))
        previous.append(end)
        n += 1
    same("unterminated paragraph", words, [])


class Placement(NamedTuple):
    """One actual training placement, possibly ending at the question."""

    p: int
    s: int
    page: int
    gap: Words
    reply: Words


class Training:
    """Find explicit placements from the shared last-three position lists."""

    def __init__(self, files: Files) -> None:
        """Read the same raw paragraphs and shared training article boundaries."""
        self.files = files
        self.text = files.read(files.index / "text")
        self.starts = files.read(files.index / "starts")
        self.pages = files.read(files.prose / "train/pages")
        self.counts = files.read(files.index / "counts")
        self.positions = files.read(files.index / "positions")
        same("training pages", len(self.pages), len(self.starts) - 1)
        same("training positions", len(self.positions), self.counts[-1])

    def check_index(self) -> None:
        """Check coverage, order and paragraph boundaries for the whole small index."""
        seen = bytearray(len(self.text))
        same("initial End", tuple(self.text[:2]), (0, 0))
        same("initial counts", tuple(self.counts[:2]), (0, 0))
        for x in range(1, len(self.counts) - 1):
            previous = (0, 0, 0)
            for i in range(self.counts[x], self.counts[x + 1]):
                p = self.positions[i]
                if p < 2 or self.text[p] != x or seen[p]:
                    raise ValueError(("bad training position", x, p))
                seen[p] = 1
                y = self.text[p - 1]
                current = (y, self.text[p - 2] if y else 0, p)
                if current <= previous:
                    raise ValueError(("misordered training position", x, p))
                previous = current
        same("missing positions", seen.count(1), sum(map(bool, self.text)))
        same("initial start", self.starts[0], 2)
        same("last boundary", self.starts[-1], len(self.text))
        for row, page in enumerate(self.pages):
            lo, hi = self.starts[row : row + 2]
            if (row and page < self.pages[row - 1]) or hi <= lo + 1:
                raise ValueError(("invalid training paragraph", row))
            if self.text[hi - 1] or 0 in self.text[lo : hi - 1]:
                raise ValueError(("invalid training boundary", row))

    def postings(self, fragment: Words) -> range:
        """Locate every origin for one to three Masses without crossing End."""
        x = fragment[-1]
        if x + 1 >= len(self.counts):
            return range(0)
        first, last = self.counts[x : x + 2]
        if len(fragment) > 1:

            def key(p: int) -> tuple[int, int]:
                y = self.text[p - 1]
                return y, self.text[p - 2] if y else 0

            y = fragment[-2]
            z = fragment[-3] if len(fragment) == 3 else 0
            high = (y, z + 1) if len(fragment) == 3 else (y + 1, 0)
            first = bisect_left(self.positions, (y, z), first, last, key=key)
            last = bisect_left(self.positions, high, first, last, key=key)
        return range(first, last)

    def paired(self, triple: Words, d: int) -> bool:
        """Intersect a sorted triple list with a shifted copy in each paragraph."""
        posts = self.postings(triple)
        old = posts.start
        for i in posts:
            if i % 262144 == 0:
                self.files.checkpoint()
            target = self.positions[i] - d
            while self.positions[old] < target:
                old += 1
            if (
                self.positions[old] == target
                and 0 not in self.text[target : target + d]
            ):
                return True
        return False

    def find(self, g: Words) -> Iterator[int]:
        """Anchor on the least frequent available triple, comparing every Mass."""
        posts, offset = min(
            ((self.postings(g[i : i + 3]), i) for i in range(len(g) - 2)),
            key=lambda pair: len(pair[0]),
        )
        for j, k in enumerate(posts):
            if j and j % 8192 == 0:
                self.files.checkpoint()
            p = self.positions[k] - 2 - offset
            if p >= 2 and tuple(self.text[p : p + len(g)]) == g:
                yield p

    def returns(self, g: Words, h: int) -> tuple[int, list[Placement]]:
        """Enumerate all displacements through 31, retaining even immediate End."""
        count = 0
        sites: list[Placement] = []
        for p in self.find(g):
            count += 1
            span = tuple(self.text[p : p + 37])
            if 0 in span:
                span = span[: span.index(0)]
            for s in range(1, min(31, len(span) - h) + 1):
                if span[s : s + h] != g[:h]:
                    continue
                row = bisect_right(self.starts, p) - 1
                if p + s + h >= self.starts[row + 1]:
                    raise ValueError("Training placement crossed End")
                sites.append(
                    Placement(p, s, self.pages[row], span[6:s], span[s + h : s + 6])
                )
        return count, sites

    def shared(self, paragraph: Words) -> bool:
        """Search for whole or 32-Mass overlap by covering every possible window."""
        if len(paragraph) <= 32:
            return next(self.find(paragraph), None) is not None
        # Every 32-window has 30 possible triple starts, including one anchor.
        for i in range(29, len(paragraph) - 2, 30):
            for p in self.find(paragraph[i : i + 3]):
                left = i
                while (
                    left
                    and i - left < 29
                    and self.text[p - i + left - 1] == paragraph[left - 1]
                ):
                    left -= 1
                if (
                    left + 32 <= len(paragraph)
                    and tuple(self.text[p - i + left : p - i + left + 32])
                    == paragraph[left : left + 32]
                ):
                    return True
        return False
