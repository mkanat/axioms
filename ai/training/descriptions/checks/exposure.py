"""Exact, whole-token phrase checks for writer outputs and author rows."""

from __future__ import annotations

import mmap
from array import array
from bisect import bisect_left, bisect_right
from typing import TYPE_CHECKING, NamedTuple
from zlib import crc32

from ai.training.corpus.articles.lookup import mapped
from ai.training.descriptions.checks.requests import DATA, WORK
from ai.training.prose.live.names import lookup

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

type Words = tuple[str, ...]


def table(path: Path) -> memoryview[int]:
    """Map the little-endian ID files, with sparse reads for the large tables."""
    stream = mapped(path)
    if hasattr(mmap, "MADV_RANDOM"):
        stream.madvise(mmap.MADV_RANDOM)
    return memoryview(stream).cast("I")


class Index:
    """Look up a contiguous Collection anywhere inside one training row."""

    def __init__(self, index: Path, folder: Path | None = None) -> None:
        """Load a spelling map, coordinate tables and signed positions."""
        self.counts = table(index / "counts")
        self.starts = table(index / "starts")
        self.positions = table(index / "positions")
        self.text = table(index / "text")
        size = len(self.counts) - 1
        source = index / "words"
        slots = table(lookup(source, folder or index, size=size))
        self.spellings = mapped(source)
        self.offsets = slots[: size + 1]
        self.hashes = slots[size + 1 :]
        if self.counts[-1] != len(self.positions) or self.starts[-1] != len(self.text):
            raise ValueError("Incomplete training index")

    def identify(self, word: str) -> int:
        """Zero indicates absence. The checksum only locates an initial bucket."""
        key = word.casefold().encode()
        mask = len(self.hashes) - 1
        i = crc32(key) & mask
        while j := self.hashes[i]:
            if self.spellings[self.offsets[j] : self.offsets[j + 1] - 1] == key:
                return j
            i = (i + 1) & mask
        return 0

    def projection(self, seq: Sequence[int], k: int) -> memoryview[int]:
        """Find all sites whose final three (or two) positions match."""
        word = seq[k]
        a, b = self.counts[word : word + 2]
        for width in range(1, min(2, k) + 1):

            def previous(pos: int, step: int = width) -> int:
                return self.text[pos - step]

            a = bisect_left(self.positions, seq[k - width], a, b, key=previous)
            b = bisect_right(self.positions, seq[k - width], a, b, key=previous)
        return self.positions[a:b]

    def find(self, words: Sequence[str]) -> int:
        """Return one absolute starting position or zero if absent."""
        if isinstance(words, str):
            raise TypeError("Pass a sequence of tokens")
        if not words:
            return 0
        ids = array("I", (self.identify(word) for word in words))
        if 0 in ids:
            return 0
        end = min(
            range(len(ids)), key=lambda j: self.counts[ids[j] + 1] - self.counts[ids[j]]
        )
        k = min(len(ids) - 1, max(end, 2))
        candidates = self.projection(ids, k)
        if len(candidates) > 64 and len(ids) > 3:
            # Restrict to a smaller set of necessary positions if available.
            for i in range(len(ids) - 1, 1, -1):
                if i == k:
                    continue
                alt = self.projection(ids, i)
                if len(alt) < len(candidates):
                    candidates = alt
                    k = i
                    if len(alt) <= 64:
                        break
        for origin in candidates:
            p = origin - k
            if p >= 2 and self.text[p : p + len(ids)] == ids:
                return p
        return 0

    def contains(self, words: Sequence[str]) -> bool:
        """Test an exact contiguous sequence, never crossing a row boundary."""
        return bool(self.find(words))

    def row(self, p: int) -> int:
        """Return the zero-based row containing a nonempty occurrence."""
        if not 2 <= p < len(self.text) or not self.text[p]:
            raise ValueError("Expected an actual position")
        return bisect_right(self.starts, p) - 1


class Witness(NamedTuple):
    """Count whole description rows and record any inner and prose matches."""

    count: int
    description: int
    prose: int

    def new(self) -> bool:
        """Return whether a nonempty sequence has no position in either source."""
        return self.description == 0 and self.prose == 0


class Seen:
    """Check both training sources without reading any held-out rows."""

    def __init__(
        self,
        *,
        pilot: bool = False,
        labels: Path | None = None,
        paragraphs: Path | None = None,
    ) -> None:
        """Use the complete sources or a miniature rehearsal fixture."""
        base = WORK / "pilot" if pilot else WORK
        index = labels or base / "index"
        prose = paragraphs or (
            base / "prose" if pilot else DATA.parent / "links" / "index"
        )
        self.description = Index(index)
        self.rank = table(index / "rank")
        self.prose = Index(prose, None if pilot or paragraphs else base)
        if len(self.rank) % 2:
            raise ValueError("Missing count")

    def count(self, words: Sequence[str]) -> int:
        """Count whole descriptions equal through End, including repeated rows."""
        if isinstance(words, str):
            raise TypeError("Pass a sequence of tokens")
        ids = tuple(self.description.identify(word) for word in words)
        if not ids or 0 in ids:
            return 0
        key = (*ids, 0)
        text = self.description.text

        def candidate(i: int) -> tuple[int, ...]:
            p = self.rank[2 * i]
            return tuple(text[p : p + len(key)])

        n = len(self.rank) // 2
        i = bisect_left(range(n), key, key=candidate)
        if i < n and candidate(i) == key:
            return self.rank[2 * i + 1]
        return 0

    def observe(self, words: Sequence[str]) -> Witness:
        """Give one position for each kind of exposure."""
        if not words:
            raise ValueError("A missing target has no exposure test")
        result = Witness(
            self.count(words), self.description.find(words), self.prose.find(words)
        )
        if result.count and not result.description:
            raise ValueError("An entire row has no matching position")
        return result


def present(words: Words, prose: Words) -> bool:
    """Look for a complete case-folded interval inside the current opening."""
    n = len(words)
    return bool(words) and any(
        prose[i : i + n] == words for i in range(len(prose) - n + 1)
    )
